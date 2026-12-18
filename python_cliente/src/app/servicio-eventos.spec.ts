import { TestBed } from '@angular/core/testing';
import { ServicioEventos } from './servicio-eventos';

describe('ServicioEventos', () => {
  let service: ServicioEventos;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(ServicioEventos);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
