import { Component } from '@angular/core';

import { AsistenteComponent } from './components/asistente/asistente.component';

@Component({
  selector: 'app-root',
  imports: [AsistenteComponent],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {}