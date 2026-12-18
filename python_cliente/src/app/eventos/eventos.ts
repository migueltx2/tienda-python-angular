import { Component, computed, inject, signal } from '@angular/core';
import { ServicioEventos } from '../servicio-eventos';
import { Evento } from '../model/evento';
import { Router } from '@angular/router';

@Component({
  imports: [],
  selector: 'app-eventos',
  styleUrl: './eventos.css',
  templateUrl: './eventos.html',
})
export class Eventos {
  eventos = signal<Evento[]>([])
  busqueda = signal('')
  eventosFiltrados = computed(() => {
    const termino = this.normalizarTexto(this.busqueda())
    if (!termino) {
      return this.eventos()
    }

    return this.eventos().filter(evento => {
      const datosEvento = [
        evento.ponente,
        evento.sala,
        evento.sede,
        evento.fecha,
        evento.precio_entrada,
        evento.estado,
        evento.notas,
      ].join(' ')
      return this.normalizarTexto(datosEvento).includes(termino)
    })
  })
  servicioEventos:ServicioEventos = inject(ServicioEventos)
  router:Router = inject(Router)

  actualizarBusqueda(event: Event): void {
    if (event.target instanceof HTMLInputElement) {
      this.busqueda.set(event.target.value)
    }
  }

  private normalizarTexto(texto: string): string {
    return texto
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLocaleLowerCase()
      .trim()
  }

  ngOnInit():void{
    this.servicioEventos.obtenerEventos().subscribe( res => this.procesarRespuestaEventos(res) )
  }

  procesarRespuestaEventos(res:Evento[]){
    //alert("respuesta recibida, mira la consola")
    console.log(res)
    this.eventos.set(res)
  }

  mostrarDetalles(e:Evento){
    //alert("Mostrar detalles del evento de id: " + e.id)
    //navegar al componente detalles-evento y darle la id que queremos mostrar
    this.router.navigate(["detalles-evento", e.id])

    // this.servicioEventos.obtenerDetallesEvento(e.id).subscribe(res => this.mostrarDetallesEvento(res))
  }

  // hacerlo mejor en detalles evento
  // mostrarDetallesEvento(e:Evento){
  //   alert("Detalles del evento: " + e.ponente)
  // }

}
