import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class GrabadoraService {
  private grabador: MediaRecorder | null = null;
  private trozos: Blob[] = [];

  grabando = signal(false);


  async empezar(): Promise<void> {
    const microfono = await navigator.mediaDevices.getUserMedia({ audio: true });

    this.trozos = [];
    this.grabador = new MediaRecorder(microfono);

    this.grabador.ondataavailable = (evento) => {
      if (evento.data.size > 0) {
        this.trozos.push(evento.data);
      }
    };

    this.grabador.start();
    this.grabando.set(true);
  }

  
  parar(): Promise<Blob> {
    return new Promise((resolve, reject) => {
      const grabador = this.grabador;
      if (!grabador) {
        reject(new Error('No se está grabando.'));
        return;
      }

      grabador.onstop = () => {
        const audio = new Blob(this.trozos, { type: grabador.mimeType });

        grabador.stream.getTracks().forEach((pista) => pista.stop());
        this.grabador = null;
        this.grabando.set(false);

        resolve(audio);
      };

      grabador.stop();
    });
  }
}