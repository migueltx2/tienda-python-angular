import { Component, inject, signal } from '@angular/core';
import { Router, RouterOutlet } from '@angular/router';
import { DetallesEvento } from './detalles-evento/detalles-evento';
import { RegistroReserva } from './registro-reserva/registro-reserva';

@Component({
  imports: [RouterOutlet],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  //navegar directamente al componente eventos
  router:Router = inject(Router)
  mostrarCabecera = signal(true)

  ngOnInit(){
    this.router.navigate(["eventos"])
  }

  actualizarCabecera(componente: unknown): void {
    this.mostrarCabecera.set(
      !(componente instanceof DetallesEvento || componente instanceof RegistroReserva)
    )
  }
}
