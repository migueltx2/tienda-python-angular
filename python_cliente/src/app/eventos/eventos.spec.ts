import { ComponentFixture, TestBed } from '@angular/core/testing';
import { Eventos } from './eventos';
import { ServicioEventos } from '../servicio-eventos';
import { Router } from '@angular/router';
import { of } from 'rxjs';

describe('Eventos', () => {
  let component: Eventos;
  let fixture: ComponentFixture<Eventos>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Eventos],
      providers: [
        {
          provide: ServicioEventos,
          useValue: { obtenerEventos: () => of([]), obtenerUrlPortada: () => '' },
        },
        { provide: Router, useValue: { navigate: () => Promise.resolve(true) } },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(Eventos);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('filters events by text without case or accent sensitivity', () => {
    component.eventos.set([
      { id: 1, ponente: 'García López', sala: 'Auditorio' },
      { id: 2, ponente: 'Ana Ruiz', sala: 'Sala Turing' },
    ]);

    component.busqueda.set('garcia');
    expect(component.eventosFiltrados().map(evento => evento.id)).toEqual([1]);

    component.busqueda.set('SALA');
    expect(component.eventosFiltrados().map(evento => evento.id)).toEqual([2]);

    component.busqueda.set('sin resultados');
    expect(component.eventosFiltrados()).toEqual([]);
  });
});
