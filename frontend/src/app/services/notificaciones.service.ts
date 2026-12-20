import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { SwPush } from '@angular/service-worker';
import { firstValueFrom } from 'rxjs';

import { environment } from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class NotificacionesService {
  private http = inject(HttpClient);
  private swPush = inject(SwPush);

  disponibles = this.swPush.isEnabled;
  activadas = signal(typeof Notification !== 'undefined' && Notification.permission === 'granted');

  /** Pide permiso para enviar notificaciones y guarda este móvil en el backend. */
  async activar(): Promise<void> {
    const { clave } = await firstValueFrom(
      this.http.get<{ clave: string }>(`${environment.apiUrl}/notificaciones/clave`),
    );

    const suscripcion = await this.swPush.requestSubscription({ serverPublicKey: clave });

    await firstValueFrom(
      this.http.post(`${environment.apiUrl}/notificaciones/suscribir`, suscripcion.toJSON()),
    );

    this.activadas.set(true);
  }
}