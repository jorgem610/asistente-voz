export interface PeticionTexto {
  texto: string;
  sesion_id: string | null;
}

export interface RespuestaAsistente {
  sesion_id: string;
  texto_usuario: string;
  respuesta: string;
  audio_base64: string;
}

export interface Mensaje {
  autor: 'usuario' | 'asistente';
  texto: string;
}

export interface RespuestaRecordatorio {
  mensaje: string;
  audio_base64: string;
}