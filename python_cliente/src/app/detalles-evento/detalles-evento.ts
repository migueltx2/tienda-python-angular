import { Component, inject, signal } from '@angular/core';
import { Evento } from '../model/evento';
import { ActivatedRoute } from '@angular/router';
import { ServicioEventos } from '../servicio-eventos';
import { Router } from '@angular/router';

@Component({
  imports: [],
  selector: 'app-detalles-evento',
  styleUrl: './detalles-evento.css',
  templateUrl: './detalles-evento.html',
})
export class DetallesEvento {

  evento = signal<Evento>(new Evento)
  id_evento:number = -1

  activatedRoute:ActivatedRoute = inject(ActivatedRoute)
  servicioEventos:ServicioEventos = inject(ServicioEventos)
  router:Router = inject(Router)

  
  registroReserva(id:number){
    this.router.navigate(["registro-reserva", id])
  }

  volverEventos(){
    this.router.navigate(["eventos"])
  }

  procesarRespuesta(res:Evento){
    this.evento.set(res) 
    console.log("Evento detalles:")
    console.log(res)
  }
  
  ngOnInit(){
    this.id_evento = Number(this.activatedRoute.snapshot.paramMap.get("id"))
    this.servicioEventos.obtenerDetallesEvento(this.id_evento).subscribe(res => this.procesarRespuesta(res) )
  }

}
