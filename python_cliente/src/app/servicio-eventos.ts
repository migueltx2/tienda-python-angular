import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import { Evento } from './model/evento';
import { Reserva } from './model/reserva';

export interface RespuestaReserva {
    checkout_url: string | null;
    gratis: boolean;
}

@Service()
export class ServicioEventos {

    servidor_pythonanywhere:string = "/"
    servidor_local ="/server/"

    //segun donde estemos pues habra que asignar la ruta del servidor correspondiente
    servidor:string = this.servidor_pythonanywhere
    http:HttpClient = inject(HttpClient)

    obtenerEventos():Observable<Evento[]>{
        return this.http.get<Evento[]>(this.servidor + "rest/obtener-eventos")
    }

    obtenerDetallesEvento(id: number):Observable<Evento>{
        return this.http.get<Evento>(this.servidor + "rest/obtener-detalles-evento?id=" + id)
    }

    obtenerUrlPortada(id: number):string{
        return this.servidor + "static/imagenes/" + id + ".jpg"
    }

    registrarReserva(reserva:Reserva, id_evento:number):Observable<RespuestaReserva>{
        return this.http.post<RespuestaReserva>(
            this.servidor + "rest/registrar-reserva-evento" , 
            {
                id_evento : id_evento , 
                reserva : reserva
            }
        )
    }


}
