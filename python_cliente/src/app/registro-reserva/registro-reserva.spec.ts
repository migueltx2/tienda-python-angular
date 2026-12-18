import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router } from '@angular/router';
import { RegistroReserva } from './registro-reserva';
import { ServicioEventos } from '../servicio-eventos';

describe('RegistroReserva', () => {
  let component: RegistroReserva;
  let fixture: ComponentFixture<RegistroReserva>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RegistroReserva],
      providers: [
        { provide: ActivatedRoute, useValue: { snapshot: { paramMap: { get: () => '1' } } } },
        { provide: Router, useValue: { navigate: () => Promise.resolve(true) } },
        { provide: ServicioEventos, useValue: {} },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(RegistroReserva);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('requires eight valid fields before enabling reservation submission', async () => {
    const form = fixture.nativeElement.querySelector('form') as HTMLFormElement;
    const submit = form.querySelector('button[type="submit"]') as HTMLButtonElement;
    const values: Record<string, string> = {
      nombre: 'Ana',
      apellidos: 'Garcia Lopez',
      email: 'ana@example.com',
      telefono: '+34 600 123 456',
      dni: '00000000T',
      fecha_nacimiento: '1990-05-10',
      direccion: 'Calle Mayor 12',
      codigo_postal: '28001',
    };

    expect(form.querySelectorAll('input')).toHaveLength(8);
    expect(Array.from(form.querySelectorAll('input')).every(input => input.required)).toBe(true);
    expect(submit.disabled).toBe(true);

    for (const [name, value] of Object.entries(values)) {
      const input = form.querySelector(`[name="${name}"]`) as HTMLInputElement;
      input.value = value;
      input.dispatchEvent(new Event('input', { bubbles: true }));
    }

    await fixture.whenStable();
    fixture.detectChanges();

    expect(submit.disabled).toBe(false);
  });
});
