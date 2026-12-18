import { Routes } from '@angular/router';
import { Eventos } from './eventos/eventos';
import { DetallesEvento } from './detalles-evento/detalles-evento';
import { RegistroReserva } from './registro-reserva/registro-reserva';

export const routes: Routes = [
    { path : "eventos" , component: Eventos},
    { path : "detalles-evento/:id" , component: DetallesEvento},
    { path : "registro-reserva/:id" , component: RegistroReserva}
];
