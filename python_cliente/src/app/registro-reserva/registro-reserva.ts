import { Component, inject } from '@angular/core';
import { HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { RespuestaReserva, ServicioEventos } from '../servicio-eventos';
import { ActivatedRoute, Router } from '@angular/router';
import { Reserva } from '../model/reserva';

@Component({
  imports: [FormsModule],
  selector: 'app-registro-reserva',
  styleUrl: './registro-reserva.css',
  templateUrl: './registro-reserva.html',
})
export class RegistroReserva {

  id_evento:number = -1
  reserva:Reserva = new Reserva
  procesandoPago:boolean = false

  fechaMaxima:string = this.obtenerFechaLocal()

  servicioEventos:ServicioEventos = inject(ServicioEventos)
  activatedRoute:ActivatedRoute = inject(ActivatedRoute)
  router:Router = inject(Router)

  ngOnInit(){
    this.id_evento = Number(this.activatedRoute.snapshot.paramMap.get("id"))
  }

  volverEventos(): void {
    this.router.navigate(["eventos"])
  }

  obtenerFechaLocal():string{
    const hoy = new Date()
    const mes = String(hoy.getMonth() + 1).padStart(2, "0")
    const dia = String(hoy.getDate()).padStart(2, "0")
    return `${hoy.getFullYear()}-${mes}-${dia}`
  }

  registrarReserva(){
    this.procesandoPago = true
    this.servicioEventos.registrarReserva(
      this.reserva, this.id_evento).subscribe( 
        {
          next: res => this.respuestaRegistroReserva(res),
          error: (error: HttpErrorResponse) => {
            this.procesandoPago = false
            const mensaje = error.error?.error ?? "No se pudo registrar la reserva."
            alert(mensaje)
          }
        })
  }

  respuestaRegistroReserva(res:RespuestaReserva){
    if (res.checkout_url) {
      window.location.assign(res.checkout_url)
    }else if (res.gratis){
      this.procesandoPago = false
      alert("Reserva Completada")
      this.router.navigate(["eventos"])
    }else{
      this.procesandoPago = false
      alert("No se recibió una URL de pago válida.")
    }
  }
}
