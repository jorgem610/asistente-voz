import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal } from '@angular/core';

import { Mensaje, RespuestaAsistente } from '../../models/asistente.model';
import { AsistenteService } from '../../services/asistente.service';
import { GrabadoraService } from '../../services/grabadora.service';

type Estado = 'reposo' | 'escuchando' | 'pensando' | 'hablando';

@Component({
  selector: 'app-asistente',
  imports: [],
  templateUrl: './asistente.component.html',
  styleUrl: './asistente.component.scss',
})
export class AsistenteComponent {
  private asistente = inject(AsistenteService);
  grabadora = inject(GrabadoraService);

  mensajes = signal<Mensaje[]>([]);
  cargando = signal(false);
  hablando = signal(false);
  error = signal<string | null>(null);

  /** En qué está el asistente ahora mismo. Cambia el color y la animación. */
  estado = computed<Estado>(() => {
    if (this.grabadora.grabando()) return 'escuchando';
    if (this.cargando()) return 'pensando';
    if (this.hablando()) return 'hablando';
    return 'reposo';
  });

  ultimaRespuesta = computed(() => this.ultimoDe('asistente'));
  ultimoMensajeUsuario = computed(() => this.ultimoDe('usuario'));

  /** Busca el último mensaje de ese autor. */
  private ultimoDe(autor: Mensaje['autor']): string {
    const lista = this.mensajes();
    for (let i = lista.length - 1; i >= 0; i--) {
      if (lista[i].autor === autor) return lista[i].texto;
    }
    return '';
  }

  /** Convierte el audio que manda FastAPI en sonido y lo reproduce. */
  private reproducirAudio(audioBase64: string): void {
    const audio = new Audio(`data:audio/mpeg;base64,${audioBase64}`);
    this.hablando.set(true);
    audio.onended = () => this.hablando.set(false);
    audio.onerror = () => this.hablando.set(false);
    audio.play().catch(() => this.hablando.set(false));
  }

  /** Guarda la conversación y reproduce la respuesta. */
  private procesarRespuesta(respuesta: RespuestaAsistente): void {
    this.mensajes.update((lista) => [
      ...lista,
      { autor: 'usuario', texto: respuesta.texto_usuario },
      { autor: 'asistente', texto: respuesta.respuesta },
    ]);

    this.cargando.set(false);
    this.reproducirAudio(respuesta.audio_base64);
  }

  /** Un solo botón: si no graba, empieza. Si está grabando, para y lo envía. */
  async alternarGrabacion(): Promise<void> {
    this.error.set(null);

    if (!this.grabadora.grabando()) {
      try {
        await this.grabadora.empezar();
      } catch {
        this.error.set('No se puede usar el micrófono. Revisa los permisos.');
      }
      return;
    }

    const audio = await this.grabadora.parar();
    this.cargando.set(true);

    this.asistente.enviarAudio(audio).subscribe({
      next: (respuesta) => this.procesarRespuesta(respuesta),
      error: (err: HttpErrorResponse) => {
        this.cargando.set(false);
        const detalle = err.error?.detail;
        this.error.set(typeof detalle === 'string' ? detalle : 'Algo ha fallado. Inténtalo otra vez.');
      },
    });
  }
}