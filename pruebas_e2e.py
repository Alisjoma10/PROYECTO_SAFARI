"""Prueba de jornada en Chromium, con React real, API real y SQLite temporal."""
import re
from datetime import datetime
from pathlib import Path
from django.conf import settings
from django.test import LiveServerTestCase
from django.utils import timezone
from playwright.sync_api import sync_playwright, expect
from usuarios.models import Usuario, Rol, UsuarioRol, Trabajador
from operaciones.models import PuntoVenta, JornadaGeneral, Jornada, AsignacionPuntoVenta, Caja
from productos.models import Categoria, Menu, MenuProducto, Producto, Atraccion
from restaurante.models import Mesa, Pedido
from ventas.models import Venta
from boleteria.models import TicketAtraccion
from ventas.resumen import resumen_caja

CLAVE = 'Safari-Prueba-2026!'


class JornadaSafari(LiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        if settings.SETTINGS_MODULE != 'config.settings_e2e' or settings.DATABASES['default']['ENGINE'] != 'django.db.backends.sqlite3':
            raise RuntimeError('Usa exclusivamente --settings=config.settings_e2e')
        if not (Path(settings.BASE_DIR) / 'frontend/dist/index.html').is_file():
            raise RuntimeError('Primero compila React: npm.cmd --prefix frontend run build')
        super().setUpClass()

    def setUp(self):
        self.evidencias = Path(settings.BASE_DIR) / 'evidencias_e2e' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        self.evidencias.mkdir(parents=True)
        self.paso_actual = 'inicio'
        self.paginas = []
        self.errores_js = []
        self.addCleanup(self.guardar_resultado)
        for nombre, rol in [('admin','ADMINISTRADOR'), ('cajero','CAJERO'), ('garzon','MESERO'), ('cocina','COCINA')]:
            u = Usuario.objects.create_user(correo=f'{nombre}@example.com', nombre=nombre, password=CLAVE)
            r, _ = Rol.objects.get_or_create(nombre=rol, defaults={'descripcion': rol})
            UsuarioRol.objects.create(usuario=u, rol=r)
            if nombre == 'garzon':
                self.garzon = u
        self.rest = PuntoVenta.objects.create(nombre='Restaurante', tipo='RESTAURANTE')
        self.atr = PuntoVenta.objects.create(nombre='Atracciones', tipo='ATRACCIONES')
        self.tienda = PuntoVenta.objects.create(nombre='Tienda', tipo='TIENDA')
        self.producto(self.rest, 'Hamburguesa prueba', 5000, True)
        atraccion = Atraccion.objects.create(nombre='Safari Felinos prueba', descripcion='Prueba')
        self.producto(self.atr, 'Entrada prueba', 6000, atraccion=atraccion)
        self.producto(self.tienda, 'Peluche prueba', 3000)
        self.a1 = Mesa.objects.create(punto_venta=self.rest, identificador='A1', capacidad=4)
        self.b2 = Mesa.objects.create(punto_venta=self.rest, identificador='B2', capacidad=4)
        Trabajador.objects.create(nombre='Personal prueba', identificacion='12345678-5')
        # El garzón requiere asignación administrativa; se prepara como dato inicial.
        general = JornadaGeneral.objects.create(fecha=timezone.localdate())
        jornada = Jornada.objects.create(usuario=self.garzon, jornada_general=general)
        AsignacionPuntoVenta.objects.create(jornada=jornada, punto_venta=self.rest)

    def producto(self, pos, nombre, precio, prepara=False, atraccion=None):
        categoria = Categoria.objects.create(nombre=nombre, descripcion=nombre, tipo=pos.tipo)
        menu = Menu.objects.create(nombre=nombre, descripcion=nombre, punto_venta=pos)
        p = Producto.objects.create(nombre=nombre, descripcion=nombre, precio=precio,
                                    categoria=categoria, requiere_preparacion=prepara, atraccion=atraccion)
        MenuProducto.objects.create(menu=menu, producto=p)

    def login(self, nombre):
        contexto = self.browser.new_context(viewport={'width': 1920, 'height': 1080}, locale='es-CL')
        p = contexto.new_page()
        self.paginas.append(p)
        p.set_default_timeout(12000)
        p.on('pageerror', lambda error: self.errores_js.append(str(error)))
        p.on('dialog', lambda dialog: dialog.accept() if dialog.type == 'confirm' else dialog.dismiss())
        p.goto(self.live_server_url)
        p.locator('#correo').fill(f'{nombre}@example.com')
        p.locator('#contrasena').fill(CLAVE)
        self.boton(p, 'Iniciar sesión').click()
        expect(p.locator('.usuario')).to_contain_text(nombre, timeout=15000)
        return p

    def boton(self, p, nombre):
        return p.get_by_role('button', name=nombre, exact=True)

    def menu(self, p, nombre):
        self.boton(p.locator('.menu-opciones'), nombre).click()

    def paso(self, p, nombre):
        self.paso_actual = nombre
        print(f'\n[E2E] {nombre}', flush=True)
        self.ultima_pagina = p

    def evidencia(self, p, nombre):
        p.screenshot(path=str(self.evidencias / (nombre + '.png')), full_page=True)
        print(f'  OK: {nombre}', flush=True)

    def guardar_resultado(self):
        print(f'\nEvidencias E2E: {self.evidencias}', flush=True)

    def pos(self, p, nombre, inicial=False):
        p.locator('.opcion-pos').filter(has_text=nombre).click()
        self.boton(p, 'Ingresar al punto de venta' if inicial else 'Confirmar cambio de POS').click()
        expect(p.get_by_text('POS actual:', exact=False)).to_contain_text(nombre)

    def mesa(self, p, nombre):
        return p.locator('.mesa-card').filter(has=p.get_by_role('heading', name=nombre, exact=True))

    def producto_ui(self, p, nombre):
        p.locator('.tarjeta-venta').filter(has_text=nombre).click()

    def enviar_pedido(self, p, mesa, adicional=False):
        self.boton(p.locator('.pestanas'), 'Mesas').click()
        self.boton(self.mesa(p, mesa), 'Agregar pedido' if adicional else 'Nuevo pedido').click()
        self.producto_ui(p, 'Hamburguesa prueba')
        p.get_by_label('Observaciones').fill('Sin tomate')
        self.boton(p, 'Enviar pedido').click()
        expect(p.get_by_role('status')).to_have_text('Operación registrada.')
        expect(p.locator('.pestanas').get_by_role('button', name='Pedidos en curso')).to_have_attribute('aria-pressed', 'true')

    def pagar(self, p, total, medio, recibido=None):
        self.boton(p, 'Pagar').click()
        for m in ['Efectivo','Débito','Crédito','Transferencia']:
            expect(self.boton(p, m)).to_be_visible()
        self.boton(p, medio).click()
        if medio == 'Efectivo':
            expect(self.boton(p, 'Confirmar venta')).to_be_disabled()
            p.get_by_label('Efectivo recibido').fill(str(recibido))
            vuelto = recibido - total
            expect(p.locator('.resumen-importes')).to_contain_text('Vuelto: $' + f'{vuelto:,}'.replace(',', '.'))
        else:
            expect(p.get_by_label('Código de autorización (opcional)')).to_be_visible()
        self.boton(p, 'Confirmar venta').click()
        expect(p.locator('.comprobante')).to_contain_text('PAGADO')
        expect(p.locator('.comprobante')).to_contain_text('Total: $' + f'{total:,}'.replace(',', '.'))

    def imprimir(self, p, nombre, titulo, archivo):
        with p.context.expect_page() as popup:
            self.boton(p, nombre).click()
        q = popup.value
        expect(q.locator('main.papel h2')).to_have_text(titulo)
        q.emulate_media(media='print')
        expect(q.locator('.acciones')).to_be_hidden()
        ancho = q.locator('.papel').evaluate('(el) => parseFloat(getComputedStyle(el).width)')
        self.assertAlmostEqual(ancho, 80 * 96 / 25.4, delta=1.5)
        self.evidencia(q, archivo)
        codigo = q.locator('.codigo').inner_text() if q.locator('.codigo').count() else None
        q.close()
        return codigo

    def test_jornada_integral(self):
        # Playwright mantiene un contexto asíncrono mientras está abierto.
        # Las consultas ORM finales se ejecutan después de salir de ese contexto.
        with sync_playwright() as pw:
            self.browser = pw.chromium.launch(headless=True)
            try:
                self.ejecutar_jornada()
            except Exception:
                print(f'\nFALLO en: {self.paso_actual}', flush=True)
                for i, p in enumerate(self.paginas):
                    if not p.is_closed():
                        try:
                            p.screenshot(path=str(self.evidencias / f'ERROR_{i}.png'), full_page=True, timeout=4000)
                        except Exception:
                            pass
                raise
            finally:
                self.browser.close()

        self.paso_actual = '16 - Verificación final de la base de datos'
        print(f'\n[E2E] {self.paso_actual}', flush=True)
        self.verificar_resultados()

    def ejecutar_jornada(self):
        c = self.login('cajero')
        self.paso(c, '01 - Apertura de caja')
        self.pos(c, 'Restaurante', inicial=True)
        c.get_by_label('Monto inicial (CLP)').fill('10000')
        self.boton(c, 'Abrir caja').click()
        expect(c.get_by_role('heading', name='Cerrar caja', exact=True)).to_be_visible()
        self.evidencia(c, '01_caja_abierta')

        g = self.login('garzon')
        self.paso(g, '02 - Dos pedidos y traslado con cuenta pendiente')
        self.enviar_pedido(g, 'A1')
        self.enviar_pedido(g, 'A1', adicional=True)
        self.boton(g.locator('.pestanas'), 'Mesas').click()
        a = self.mesa(g, 'A1')
        expect(a).to_contain_text('Pendiente de cobro: $10.000')
        expect(self.boton(a, 'Finalizar atención')).to_be_disabled()
        a.locator('select').select_option(label='B2')
        self.boton(a, 'Trasladar').click()
        expect(a).to_contain_text('DISPONIBLE')
        expect(self.mesa(g, 'B2')).to_contain_text('Pendiente de cobro: $10.000')
        self.evidencia(g, '02_traslado_mesa')

        k = self.login('cocina')
        self.paso(k, '03 - Cocina prepara ambos pedidos')
        for _ in range(2):
            self.boton(k, 'Iniciar preparación').first.click()
            self.boton(k, 'Marcar listo').first.click()
            # Esperar que desaparezca el botón de la orden recién completada.
            expect(k.get_by_text('COCINA — LISTO', exact=True)).to_have_count(_ + 1)
        self.evidencia(k, '03_cocina_lista')

        self.paso(g, '04 - Garzón entrega pedidos')
        self.boton(g.locator('.pestanas'), 'Pedidos en curso').click()
        self.boton(g, 'Actualizar').click()
        for i in range(2):
            self.boton(g, 'Confirmar entrega').first.click()
            expect(g.get_by_text('ENTREGADO', exact=True)).to_have_count(i + 1)
        self.evidencia(g, '04_entrega')

        self.paso(c, '05 - Cobro consolidado y vuelto')
        self.menu(c, 'Punto de venta')
        c.get_by_role('button', name=re.compile(r'Mesa B2.*2 pedido')).click()
        self.pagar(c, 10000, 'Efectivo', 20000)
        self.evidencia(c, '05_cobro_consolidado')
        self.boton(c, 'Continuar').click()
        self.boton(g.locator('.pestanas'), 'Mesas').click()
        self.boton(g, 'Actualizar').click()
        b = self.mesa(g, 'B2')
        self.boton(b, 'Finalizar atención').click()
        expect(b).to_contain_text('DISPONIBLE')
        self.evidencia(g, '06_mesa_liberada')

        self.paso(c, '07 - Venta directa de restaurante')
        self.producto_ui(c, 'Hamburguesa prueba')
        self.pagar(c, 5000, 'Efectivo', 10000)
        self.boton(c, 'Continuar').click()

        self.paso(c, '08 - Rotación y venta de dos entradas')
        self.menu(c, 'Mi caja / cambiar POS')
        self.pos(c, 'Atracciones')
        self.menu(c, 'Punto de venta')
        self.producto_ui(c, 'Entrada prueba')
        self.producto_ui(c, 'Entrada prueba')
        self.pagar(c, 12000, 'Débito')
        expect(c.locator('.comprobante .ticket-digital')).to_have_count(2)
        self.evidencia(c, '08_entradas_emitidas')
        self.imprimir(c, 'Imprimir comprobante (80 mm)', 'COMPROBANTE DE VENTA', '09_comprobante_80mm')
        codigo1 = self.imprimir(c, 'Imprimir ticket 1', 'ENTRADA A ATRACCIÓN', '10_ticket_1')
        codigo2 = self.imprimir(c, 'Imprimir ticket 2', 'ENTRADA A ATRACCIÓN', '11_ticket_2')
        self.assertTrue(codigo1 and codigo2 and codigo1 != codigo2)
        self.boton(c, 'Continuar').click()

        self.paso(c, '12 - Tienda y precio autorizado')
        self.menu(c, 'Mi caja / cambiar POS')
        self.pos(c, 'Tienda')
        self.menu(c, 'Punto de venta')
        self.producto_ui(c, 'Peluche prueba')
        c.get_by_text('Observaciones / precio especial', exact=True).click()
        expect(c.get_by_label('Precio unitario', exact=True)).to_have_count(0)
        self.boton(c, 'Solicitar precio especial').click()
        c.get_by_label('Nuevo precio unitario').fill('2500')
        c.get_by_label('Correo del administrador').fill('admin@example.com')
        c.get_by_label('Contraseña del administrador').fill(CLAVE)
        self.boton(c, 'Autorizar precio').click()
        expect(c.get_by_text('Autorizado por', exact=False)).to_be_visible()
        self.pagar(c, 2500, 'Crédito')
        self.evidencia(c, '12_venta_tienda')
        self.boton(c, 'Continuar').click()

        self.paso(c, '13 - Consumo interno mensual y liquidación')
        self.producto_ui(c, 'Peluche prueba')
        self.boton(c, 'Pagar').click()
        c.get_by_label('Modalidad').select_option('INTERNO_MENSUAL')
        c.get_by_label('Trabajador').select_option(label='Personal prueba')
        self.boton(c, 'Confirmar venta').click()
        expect(c.locator('.comprobante')).to_contain_text('PENDIENTE')
        self.boton(c, 'Continuar').click()
        self.menu(c, 'Consumo interno')
        self.boton(c, 'Ver / liquidar').click()
        self.boton(c, 'Transferencia').click()
        self.boton(c, 'Liquidar consumo').click()
        expect(c.get_by_text('No hay consumos pendientes.')).to_be_visible()
        self.evidencia(c, '13_consumo_liquidado')

        self.paso(c, '14 - Cierre y cuadratura')
        self.menu(c, 'Mi caja / cambiar POS')
        expect(c.get_by_role('heading', name='Efectivo esperado: $25.000')).to_be_visible()
        c.get_by_label('Efectivo contado').fill('25000')
        self.boton(c, 'Cerrar caja').click()
        expect(c.get_by_role('heading', name='Abrir nueva caja')).to_be_visible()
        self.evidencia(c, '14_caja_cerrada')

        a = self.login('admin')
        self.paso(a, '15 - Reportes administrativos')
        expect(a.get_by_role('heading', name='Historial de ventas')).to_be_visible()
        expect(a.locator('.indicador').filter(has_text='Total vendido')).to_contain_text('$32.500')
        self.evidencia(a, '15_reportes')
        for p in self.paginas:
            p.context.close()

    def verificar_resultados(self):
        self.assertEqual(Venta.objects.count(), 5)
        self.assertEqual(TicketAtraccion.objects.count(), 2)
        self.assertEqual(Caja.objects.count(), 1)
        caja = Caja.objects.get()
        self.assertEqual(caja.estado, 'CERRADA')
        self.assertEqual(resumen_caja(caja)['efectivo_esperado'], 25000)
        self.assertEqual(Pedido.objects.filter(atencion__isnull=False, estado='ENTREGADO').count(), 2)
        self.assertEqual(Pedido.objects.filter(atencion__isnull=False).values('venta_id').distinct().count(), 1)
        self.assertFalse(Venta.objects.exclude(estado_pago='PAGADO').exists())
        self.assertEqual(self.errores_js, [], self.errores_js)
        print('\nJORNADA E2E APROBADA', flush=True)
