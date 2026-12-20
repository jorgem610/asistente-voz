import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, signal } from '@angular/core';

import { Mensaje, RespuestaAsistente } from '../../models/asistente.model';
import { AsistenteService } from '../../services/asistente.service';
import { GrabadoraService } from '../../services/grabadora.service';
import { NotificacionesService } from '../../services/notificaciones.service';

type Estado = 'reposo' | 'escuchando' | 'pensando' | 'hablando';

@Component({
  selector: 'app-asistente',
  imports: [],
  templateUrl: './asistente.component.html',
  styleUrl: './asistente.component.scss',
})
export class AsistenteComponent implements OnInit {
  private asistente = inject(AsistenteService);
  grabadora = inject(GrabadoraService);
  notificaciones = inject(NotificacionesService);

  mensajes = signal<Mensaje[]>([]);
  cargando = signal(false);
  hablando = signal(false);
  error = signal<string | null>(null);
  audioPendiente = signal<string | null>(null);

  /** En qué está el asistente ahora mismo. Cambia el color y la animación. */
  estado = computed<Estado>(() => {
    if (this.grabadora.grabando()) return 'escuchando';
    if (this.cargando()) return 'pensando';
    if (this.hablando()) return 'hablando';
    return 'reposo';
  });

  ultimaRespuesta = computed(() => this.ultimoDe('asistente'));
  ultimoMensajeUsuario = computed(() => this.ultimoDe('usuario'));

  /** Al abrir la app desde una notificación, lee el recordatorio en voz alta. */
  ngOnInit(): void {
    const id = Number(new URLSearchParams(window.location.search).get('recordatorio'));
    if (!id) return;

    history.replaceState(null, '', '/');

    this.asistente.leerRecordatorio(id).subscribe({
      next: (recordatorio) => {
        this.mensajes.update((lista) => [...lista, { autor: 'asistente', texto: recordatorio.mensaje }]);
        this.reproducirAudio(recordatorio.audio_base64);
      },
      error: () => this.error.set('No he podido cargar el recordatorio.'),
    });
  }

  /** Busca el último mensaje de ese autor. */
  private ultimoDe(autor: Mensaje['autor']): string {
    const lista = this.mensajes();
    for (let i = lista.length - 1; i >= 0; i--) {
      if (lista[i].autor === autor) return lista[i].texto;
    }
    return '';
  }

  /** Reproduce el audio. Si el móvil no deja, lo guarda para cuando toque el círculo. */
  private reproducirAudio(audioBase64: string): void {
    const audio = new Audio(`data:audio/mpeg;base64,${audioBase64}`);
    this.hablando.set(true);
    audio.onended = () => this.hablando.set(false);
    audio.onerror = () => this.hablando.set(false);
    audio.play().catch(() => {
      this.hablando.set(false);
      this.audioPendiente.set(audioBase64);
    });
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

  /** Un solo botón: si hay un audio pendiente lo reproduce; si no, graba o envía. */
  async alternarGrabacion(): Promise<void> {
    this.error.set(null);

    const pendiente = this.audioPendiente();
    if (pendiente) {
      this.audioPendiente.set(null);
      this.reproducirAudio(pendiente);
      return;
    }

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

  /** Pide permiso para enviar recordatorios a este móvil. */
  async activarAvisos(): Promise<void> {
    this.error.set(null);
    try {
      await this.notificaciones.activar();
    } catch {
      this.error.set('No se han podido activar los avisos. Revisa los permisos.');
    }
  }
}