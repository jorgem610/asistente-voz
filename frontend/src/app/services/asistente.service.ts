import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';

import { environment } from '../../environments/environment';

import { PeticionTexto, RespuestaAsistente, RespuestaRecordatorio } from '../models/asistente.model';

@Injectable({ providedIn: 'root' })
export class AsistenteService {
  private http = inject(HttpClient);
  private sesionId = signal<string | null>(null);


  enviarTexto(texto: string): Observable<RespuestaAsistente> {
    const peticion: PeticionTexto = { texto, sesion_id: this.sesionId() };

    return this.http
      .post<RespuestaAsistente>(`${environment.apiUrl}/texto`, peticion)
      .pipe(tap((respuesta) => this.sesionId.set(respuesta.sesion_id)));
  }

    
  enviarAudio(audio: Blob): Observable<RespuestaAsistente> {
    const datos = new FormData();
    datos.append('audio', audio, 'audio.webm');

    const sesionId = this.sesionId();
    if (sesionId) {
      datos.append('sesion_id', sesionId);
    }

    return this.http
      .post<RespuestaAsistente>(`${environment.apiUrl}/voz`, datos)
      .pipe(tap((respuesta) => this.sesionId.set(respuesta.sesion_id)));
  }

  leerRecordatorio(id: number): Observable<RespuestaRecordatorio> {
    return this.http.get<RespuestaRecordatorio>(`${environment.apiUrl}/recordatorios/${id}`);
  }
}