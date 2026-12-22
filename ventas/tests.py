from datetime import datetime, timedelta
from unittest.mock import patch
from uuid import uuid4
from zoneinfo import ZoneInfo

from django.test import TestCase
from rest_framework.test import APIClient

from usuarios.models import Usuario, Rol, UsuarioRol, Trabajador
from operaciones.models import PuntoVenta, JornadaGeneral, Jornada, AsignacionPuntoVenta, Caja
from productos.models import Categoria, Producto, Menu, MenuProducto, Atraccion
from ventas.models import Venta, Pago
from restaurante.models import Mesa, Pedido, OrdenPreparacion
from boleteria.models import TicketAtraccion
from operaciones.servicios_jornada import cerrar_jornadas_vencidas, hora_cierre
from ventas.resumen import resumen_caja


class PruebasPOS(TestCase):
    def setUp(self):
        self.ahora = datetime(2026, 12, 7, 12, 0, tzinfo=ZoneInfo('America/Santiago'))
        self.reloj = patch('django.utils.timezone.now', return_value=self.ahora)
        self.reloj.start()
        self.addCleanup(self.reloj.stop)
        self.cliente = APIClient()
        self.admin = self.crear_usuario('admin', 'ADMINISTRADOR')
        self.cajero = self.crear_usuario('cajero', 'CAJERO')
        self.garzon = self.crear_usuario('garzon', 'MESERO')
        self.cocina = self.crear_usuario('cocina', 'COCINA')
        self.pos = PuntoVenta.objects.create(nombre='Restaurante', tipo='RESTAURANTE')
        self.tienda = PuntoVenta.objects.create(nombre='Tienda', tipo='TIENDA')
        self.boleteria = PuntoVenta.objects.create(nombre='Atracciones', tipo='ATRACCIONES')
        self.general = JornadaGeneral.objects.create(fecha=self.ahora.date())
        self.jornada = Jornada.objects.create(usuario=self.cajero, jornada_general=self.general)
        self.asignacion = AsignacionPuntoVenta.objects.create(jornada=self.jornada, punto_venta=self.pos)
        self.caja = Caja.objects.create(jornada=self.jornada, monto_inicial=10000)
        j = Jornada.objects.create(usuario=self.garzon, jornada_general=self.general)
        AsignacionPuntoVenta.objects.create(jornada=j, punto_venta=self.pos)
        self.producto = self.crear_producto(self.pos, 'Hamburguesa', 5000, True)
        self.peluche = self.crear_producto(self.tienda, 'Peluche', 3000)
        self.atraccion = Atraccion.objects.create(nombre='Leones', descripcion='Safari de prueba')
        self.entrada = self.crear_producto(self.boleteria, 'Entrada', 6000, atraccion=self.atraccion)
        self.mesa = Mesa.objects.create(punto_venta=self.pos, identificador='A1', capacidad=4)
        self.mesa2 = Mesa.objects.create(punto_venta=self.pos, identificador='A2', capacidad=4)

    def crear_usuario(self, nombre, rol):
        usuario = Usuario.objects.create_user(correo=nombre+'@example.com', nombre=nombre, password='Zebra$420xYb!')
        perfil, _ = Rol.objects.get_or_create(nombre=rol, defaults={'descripcion': rol})
        UsuarioRol.objects.create(usuario=usuario, rol=perfil)
        return usuario

    def crear_producto(self, pos, nombre, precio, prepara=False, atraccion=None):
        categoria = Categoria.objects.create(nombre=nombre, descripcion=nombre, tipo=pos.tipo)
        menu = Menu.objects.create(nombre=nombre, descripcion=nombre, punto_venta=pos)
        producto = Producto.objects.create(nombre=nombre, descripcion=nombre, categoria=categoria, precio=precio, requiere_preparacion=prepara, atraccion=atraccion)
        MenuProducto.objects.create(menu=menu, producto=producto)
        return producto

    def venta(self, **cambios):
        datos = {'codigo': str(uuid4()), 'punto_id': self.pos.pk, 'items': [{'producto_id': self.producto.pk, 'cantidad': 1}], 'pagos': [{'medio': 'EFECTIVO', 'monto': 5000, 'recibido': 10000}]}
        datos.update(cambios)
        return datos

    def post(self, ruta, datos):
        return self.cliente.post(ruta, datos, format='json')

    def test_venta_y_vuelto_sin_duplicar(self):
        self.cliente.force_authenticate(self.cajero)
        datos = self.venta()
        respuesta = self.post('/api/ventas/', datos)
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        self.assertEqual(respuesta.data['vuelto'], 5000)
        self.assertEqual(respuesta.data['pagos'], [{'medio': 'EFECTIVO', 'monto': 5000}])
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 201)
        self.assertEqual(Venta.objects.count(), 1)
        self.assertEqual(Pago.objects.count(), 1)
        self.assertEqual(resumen_caja(self.caja)['efectivo_esperado'], 15000)
        self.assertEqual(resumen_caja(self.caja)['efectivo_recibido'], 10000)
        self.assertEqual(resumen_caja(self.caja)['vuelto_entregado'], 5000)
        self.assertEqual(OrdenPreparacion.objects.get().destino, 'COCINA')

    def test_montos_y_cantidades_invalidos(self):
        self.cliente.force_authenticate(self.cajero)
        for valor in ['e', '-', '-1', '1e3', 1.5, -1, True, '5000']:
            datos = self.venta(pagos=[{'medio': 'EFECTIVO', 'monto': valor}])
            self.assertEqual(self.post('/api/ventas/', datos).status_code, 400, valor)
        for valor in [0, -1, '1', 1.1, True]:
            datos = self.venta(items=[{'producto_id': self.producto.pk, 'cantidad': valor}])
            self.assertEqual(self.post('/api/ventas/', datos).status_code, 400, valor)
        self.assertEqual(Venta.objects.count(), 0)
        self.assertEqual(Pago.objects.count(), 0)

    def test_pago_incorrecto_revierte_venta(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/', self.venta(pagos=[{'medio': 'EFECTIVO', 'monto': 4999}])).status_code, 400)
        self.assertFalse(Venta.objects.exists())
        self.assertFalse(Pedido.objects.exists())

    def test_permisos_y_catalogo(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.cliente.get('/api/personal/').status_code, 403)
        self.assertEqual(self.cliente.get('/api/productos/').status_code, 403)
        self.assertEqual(self.cliente.get('/api/reportes/').status_code, 403)
        self.assertEqual([p['id'] for p in self.cliente.get('/api/ventas/').data['productos']], [self.producto.pk])
        self.assertEqual(self.post('/api/ventas/', self.venta(items=[{'producto_id': self.peluche.pk, 'cantidad': 1}])).status_code, 400)
        self.cliente.force_authenticate(self.cocina)
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 403)

    def test_precio_especial_requiere_autorizacion(self):
        self.cliente.force_authenticate(self.cajero)
        datos = self.venta(items=[{'producto_id':self.producto.pk,'cantidad':1,'precio':4000}], pagos=[{'medio':'DEBITO','monto':4000}])
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 400)
        permiso = {'codigo':datos['codigo'], 'punto_id':self.pos.pk, 'producto_id':self.producto.pk, 'cantidad':1, 'precio':4000, 'correo':self.admin.correo, 'clave':'Zebra$420xYb!'}
        respuesta = self.post('/api/autorizar-precio/', permiso)
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        datos['items'][0]['autorizacion_precio'] = respuesta.data['autorizacion']
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 201)
        self.assertEqual(Venta.objects.get().detalleventa_set.get().autorizado_por, self.admin)

    def test_asignacion_administrativa_y_tickets(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'cerrar','monto':10000}).status_code,200)
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.cajero.pk,'punto_id':self.boleteria.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':10000}).status_code,200)
        caja_atr = Caja.objects.get(jornada=self.jornada, estado='ABIERTA')
        datos = self.venta(punto_id=self.boleteria.pk, items=[{'producto_id':self.entrada.pk,'cantidad':2}], pagos=[{'medio':'DEBITO','monto':12000}])
        respuesta = self.post('/api/ventas/', datos)
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        self.assertEqual(len(respuesta.data['tickets']), 2)
        self.assertEqual(len({t['codigo'] for t in respuesta.data['tickets']}), 2)
        self.assertTrue(all(t['producto'] == self.entrada.nombre and t['estado'] == 'EMITIDO' for t in respuesta.data['tickets']))
        self.assertEqual(respuesta.data['pagos'], [{'medio': 'DEBITO', 'monto': 12000}])
        self.assertEqual(TicketAtraccion.objects.count(), 2)
        self.assertEqual(Pago.objects.get().caja_id, caja_atr.pk)
        self.atraccion.estado=False; self.atraccion.save()
        datos['codigo']=str(uuid4())
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 400)

    def test_tarifas_diferenciadas_confirmacion_y_tickets(self):
        self.entrada.imagen = '/imagenes/atracciones/base.webp'
        self.entrada.save(update_fields=['imagen'])
        tarifa = Producto.objects.create(nombre='Entrada infantil', descripcion='Menores de 12 años',
            categoria=self.entrada.categoria, atraccion=self.atraccion, precio=3500)
        MenuProducto.objects.create(menu=self.entrada.menuproducto_set.first().menu, producto=tarifa)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'cerrar','monto':10000}).status_code,200)
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.cajero.pk,'punto_id':self.boleteria.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':10000}).status_code,200)
        catalogo = {p['id']:p for p in self.cliente.get('/api/ventas/').data['productos']}
        self.assertFalse(catalogo[self.entrada.pk]['requiere_confirmacion'])
        self.assertTrue(catalogo[tarifa.pk]['requiere_confirmacion'])
        self.assertEqual(catalogo[tarifa.pk]['imagen_atraccion'], self.entrada.imagen)
        self.assertEqual(catalogo[tarifa.pk]['descripcion'], 'Menores de 12 años')
        self.assertEqual(catalogo[tarifa.pk]['atraccion_id'], catalogo[self.entrada.pk]['atraccion_id'])
        datos = self.venta(punto_id=self.boleteria.pk, items=[
            {'producto_id':self.entrada.pk,'cantidad':2}, {'producto_id':tarifa.pk,'cantidad':1}],
            pagos=[{'medio':'DEBITO','monto':15500}])
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 400)
        self.assertFalse(Venta.objects.exists())
        datos['items'][1]['confirmacion_tarifa'] = False
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 400)
        datos['items'][1]['confirmacion_tarifa'] = True
        respuesta = self.post('/api/ventas/', datos)
        self.assertEqual(respuesta.status_code,201,respuesta.data)
        self.assertEqual(respuesta.data['total'],15500)
        self.assertEqual(len(respuesta.data['tickets']),3)
        self.assertEqual(len(set(t['codigo'] for t in respuesta.data['tickets'])),3)
        self.assertEqual(sum(t['producto']==tarifa.nombre for t in respuesta.data['tickets']),1)
        self.entrada.estado = False
        self.entrada.save(update_fields=['estado'])
        catalogo = self.cliente.get('/api/ventas/').data['productos']
        self.assertEqual(len(catalogo),1)
        self.assertTrue(catalogo[0]['requiere_confirmacion'])

    def test_pedido_garzon_entrega_sin_perfil_cocina(self):
        self.cliente.force_authenticate(self.garzon)
        respuesta = self.post('/api/restaurante/', {'accion':'pedido','codigo':str(uuid4()),'punto_id':self.pos.pk,'mesa_id':self.mesa.pk,'items':[{'producto_id':self.producto.pk,'cantidad':1,'observaciones':'Sin tomate'}]})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        pedido=Pedido.objects.get()
        self.assertEqual(self.post('/api/restaurante/', {'accion':'trasladar','mesa_id':self.mesa.pk,'destino_id':self.mesa2.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cocina)
        self.assertEqual(self.cliente.get('/api/restaurante/').status_code,403)
        self.assertEqual(self.cliente.get('/api/sesion/').json()['usuario'],None)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/',self.venta(items=[],pedido_id=pedido.pk)).status_code,201)
        self.cliente.force_authenticate(self.garzon)
        self.assertEqual(self.post('/api/restaurante/', {'accion':'entregar','pedido_id':pedido.pk}).status_code,200)
        self.assertEqual(self.post('/api/restaurante/', {'accion':'liberar','mesa_id':self.mesa2.pk}).status_code,200)
        self.mesa2.refresh_from_db(); self.assertEqual(self.mesa2.estado,'DISPONIBLE')

    def test_cierre_automatico_y_prohibicion_de_venta(self):
        with patch('django.utils.timezone.now', return_value=hora_cierre(self.general.fecha)+timedelta(seconds=1)):
            self.assertEqual(cerrar_jornadas_vencidas(),1)
            self.caja.refresh_from_db()
            self.assertEqual(self.caja.tipo_cierre,'AUTOMATICO')
            self.assertIsNone(self.caja.monto_final)
            self.cliente.force_authenticate(self.cajero)
            self.assertEqual(self.post('/api/ventas/',self.venta()).status_code,400)

    def test_consumo_interno_y_liquidacion(self):
        trabajador=Trabajador.objects.create(nombre='Personal prueba', identificacion='12345678-5')
        self.cliente.force_authenticate(self.cajero)
        datos=self.venta(modalidad='INTERNO_MENSUAL',trabajador_id=trabajador.pk,pagos=[])
        self.assertEqual(self.post('/api/ventas/',datos).status_code,201)
        self.assertEqual(Venta.objects.get().estado_pago,'PENDIENTE')
        self.assertFalse(Pago.objects.exists())
        # La fecha de creación de la venta determina el mes contable.
        from django.utils import timezone
        mes=timezone.localtime(Venta.objects.get().fecha).strftime('%Y-%m')
        self.assertEqual(self.post('/api/consumos/',{'codigo':str(uuid4()),'trabajador_id':trabajador.pk,'mes':mes,'pagos':[{'medio':'EFECTIVO','monto':5000,'recibido':5000}]}).status_code,200)
        self.assertEqual(Venta.objects.get().estado_pago,'PAGADO')

    def test_categoria_incompatible_y_pos_ampliable(self):
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/configuracion/pos/', {'nombre':'Cafetería','tipo':'RESTAURANTE','estado':True}).status_code,201)
        self.assertEqual(self.post('/api/configuracion/pos/', {'nombre':'Cafetería','tipo':'RESTAURANTE','estado':True}).status_code,400)
        menu=self.peluche.menuproducto_set.first().menu_id
        datos={'nombre':'Incorrecto','descripcion':'Prueba','precio':5000,'categoria':self.producto.categoria_id,'menu_ids':[menu]}
        self.assertEqual(self.post('/api/productos/',datos).status_code,400)

    def test_entradas_solo_desde_control_atracciones(self):
        self.cliente.force_authenticate(self.admin)
        menu = self.entrada.menuproducto_set.first().menu_id
        entrada = {'nombre': 'Tarifa infantil', 'descripcion': 'Entrada diferenciada',
                   'precio': 3500, 'categoria': self.entrada.categoria_id,
                   'atraccion': self.atraccion.pk, 'menu_ids': [menu]}
        # La administración de productos no crea ni modifica entradas.
        respuesta = self.post('/api/productos/', entrada)
        self.assertEqual(respuesta.status_code, 400, respuesta.data)
        self.assertIn('Control de atracciones', respuesta.data['error'])
        respuesta = self.cliente.patch(f'/api/productos/{self.entrada.pk}/', {'precio': 1000}, format='json')
        self.assertEqual(respuesta.status_code, 400, respuesta.data)
        respuesta = self.cliente.patch(f'/api/productos/{self.producto.pk}/', dict(entrada, requiere_preparacion=False), format='json')
        self.assertEqual(respuesta.status_code, 400, respuesta.data)
        self.assertIn('Control de atracciones', respuesta.data['error'])
        # El flujo específico permite crear y editar tarifas como antes.
        ruta = f'/api/atracciones/{self.atraccion.pk}/entradas/'
        respuesta = self.post(ruta, entrada)
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        tarifa = Producto.objects.get(nombre='Tarifa infantil', atraccion=self.atraccion)
        respuesta = self.cliente.patch(f'{ruta}{tarifa.pk}/', {'precio': 4000}, format='json')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        tarifa.refresh_from_db()
        self.assertEqual(tarifa.precio, 4000)
        self.entrada.refresh_from_db()
        self.assertEqual(self.entrada.precio, 6000)
        # El catálogo general todavía proporciona los datos para la pantalla de atracciones.
        catalogo = self.cliente.get('/api/productos/').data
        self.assertIn(tarifa.pk, [p['id'] for p in catalogo['productos']])
        # Se pueden seguir creando y editando productos normales.
        datos = {'nombre': 'Bebida', 'descripcion': 'Prueba', 'precio': 1000,
                 'categoria': self.producto.categoria_id,
                 'menu_ids': [self.producto.menuproducto_set.first().menu_id]}
        respuesta = self.post('/api/productos/', datos)
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        respuesta = self.cliente.patch(f"/api/productos/{respuesta.data['id']}/", {'precio': 1500}, format='json')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)

    def test_eliminacion_exclusiva_del_administrador(self):
        rutas = [f'/api/productos/{self.producto.pk}/',
                 f'/api/atracciones/{self.atraccion.pk}/',
                 f'/api/atracciones/{self.atraccion.pk}/entradas/{self.entrada.pk}/']
        for usuario in (None, self.cajero, self.garzon, self.cocina):
            self.cliente.force_authenticate(usuario)
            for ruta in rutas:
                self.assertEqual(self.cliente.delete(ruta).status_code, 403)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())
        self.assertTrue(Atraccion.objects.filter(pk=self.atraccion.pk).exists())
        self.assertTrue(Producto.objects.filter(pk=self.entrada.pk).exists())

    def test_eliminar_producto_sin_historial(self):
        self.cliente.force_authenticate(self.admin)
        pk = self.peluche.pk
        menu = self.peluche.menuproducto_set.first().menu
        self.assertEqual(self.cliente.delete(f'/api/productos/{pk}/').status_code, 200)
        self.assertFalse(Producto.objects.filter(pk=pk).exists())
        self.assertFalse(MenuProducto.objects.filter(producto_id=pk).exists())
        self.assertTrue(Menu.objects.filter(pk=menu.pk).exists())
        self.assertEqual(self.cliente.delete(f'/api/productos/{pk}/').status_code, 404)
        # Las entradas solo se administran desde su propia sección.
        self.assertEqual(self.cliente.delete(f'/api/productos/{self.entrada.pk}/').status_code, 400)

    def test_eliminar_producto_vendido_archiva_y_conserva_historial(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 201)
        self.cliente.force_authenticate(self.admin)
        respuesta = self.cliente.delete(f'/api/productos/{self.producto.pk}/')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertTrue(respuesta.data['archivado'])
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk, estado=False, eliminado=True).exists())
        self.assertNotIn(self.producto.pk, [p['id'] for p in self.cliente.get('/api/productos/').data['productos']])
        self.assertEqual(self.cliente.patch(f'/api/productos/{self.producto.pk}/', {'estado': True}, format='json').status_code, 404)
        self.cliente.force_authenticate(self.cajero)
        self.assertNotIn(self.producto.pk, [p['id'] for p in self.cliente.get('/api/ventas/').data['productos']])
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 400)
        self.assertTrue(MenuProducto.objects.filter(producto=self.producto).exists())
        self.assertEqual(Venta.objects.get().detalleventa_set.get().producto, self.producto)
        # Se puede crear un producto con el mismo nombre sin alterar la venta anterior.
        self.cliente.force_authenticate(self.admin)
        respuesta = self.post('/api/productos/', {
            'nombre': self.producto.nombre, 'descripcion': 'Producto corregido',
            'precio': 5500, 'categoria': self.producto.categoria_id,
            'menu_ids': [self.producto.menuproducto_set.first().menu_id],
            'estado': True,
        })
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        self.assertNotEqual(respuesta.data['id'], self.producto.pk)
        self.assertEqual(Producto.objects.filter(nombre=self.producto.nombre, eliminado=False).count(), 1)
        self.assertEqual(Venta.objects.get().detalleventa_set.get().precio_unitario, 5000)

    def test_eliminar_producto_con_pedido_pendiente(self):
        self.cliente.force_authenticate(self.garzon)
        respuesta = self.post('/api/restaurante/', {
            'accion': 'pedido', 'codigo': str(uuid4()), 'punto_id': self.pos.pk,
            'mesa_id': self.mesa.pk, 'items': [{'producto_id': self.producto.pk, 'cantidad': 1}],
        })
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertFalse(Venta.objects.exists())
        self.cliente.force_authenticate(self.admin)
        respuesta = self.cliente.delete(f'/api/productos/{self.producto.pk}/')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertTrue(respuesta.data['archivado'])
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk, eliminado=True, estado=False).exists())
        self.assertTrue(MenuProducto.objects.filter(producto=self.producto).exists())
        self.assertEqual(Pedido.objects.get().detallepedido_set.get().producto, self.producto)
        # El pedido existente puede cobrarse aunque ya no se admitan nuevas ventas del producto.
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/', self.venta(items=[], pedido_id=Pedido.objects.get().pk)).status_code, 201)

    def test_eliminar_tarifas_y_atraccion_sin_historial(self):
        self.cliente.force_authenticate(self.admin)
        ruta = f'/api/atracciones/{self.atraccion.pk}/'
        tarifa = self.crear_producto(self.boleteria, 'Infantil', 3500, atraccion=self.atraccion)
        otra = Atraccion.objects.create(nombre='Otra atracción', descripcion='Prueba')
        respuesta = self.cliente.delete(f'{ruta}entradas/{self.entrada.pk}/')
        self.assertEqual(respuesta.status_code, 409, respuesta.data)
        self.assertIn('entrada general', respuesta.data['error'])
        self.assertEqual(self.cliente.delete(f'/api/atracciones/{otra.pk}/entradas/{tarifa.pk}/').status_code, 404)
        respuesta = self.cliente.delete(f'{ruta}entradas/{tarifa.pk}/')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual([p['id'] for p in respuesta.data['productos']], [self.entrada.pk])
        self.assertFalse(Producto.objects.filter(pk=tarifa.pk).exists())
        self.assertFalse(MenuProducto.objects.filter(producto_id=tarifa.pk).exists())
        # Borrar la atracción completa borra también sus tarifas sin uso.
        tarifa2 = self.crear_producto(self.boleteria, 'Otra tarifa', 4000, atraccion=self.atraccion)
        self.assertEqual(self.cliente.delete(ruta).status_code, 200)
        self.assertFalse(Atraccion.objects.filter(pk=self.atraccion.pk).exists())
        self.assertFalse(Producto.objects.filter(pk__in=[self.entrada.pk, tarifa2.pk]).exists())
        self.assertFalse(MenuProducto.objects.filter(producto_id__in=[self.entrada.pk, tarifa2.pk]).exists())
        self.assertTrue(Atraccion.objects.filter(pk=otra.pk).exists())
        self.assertEqual(self.cliente.delete(f'/api/atracciones/{otra.pk}/').status_code, 200)

    def test_eliminar_atraccion_con_ticket_archiva_toda_la_atraccion(self):
        tarifa = self.crear_producto(self.boleteria, 'Infantil', 3500, atraccion=self.atraccion)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion': 'cerrar', 'monto': 10000}).status_code, 200)
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion': 'asignar', 'usuario_id': self.cajero.pk, 'punto_id': self.boleteria.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion': 'abrir', 'monto': 10000}).status_code, 200)
        datos = self.venta(punto_id=self.boleteria.pk, items=[
            {'producto_id': tarifa.pk, 'cantidad': 1, 'confirmacion_tarifa': True}],
            pagos=[{'medio': 'DEBITO', 'monto': 3500}])
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 201)
        self.cliente.force_authenticate(self.admin)
        ruta = f'/api/atracciones/{self.atraccion.pk}/'
        respuesta = self.cliente.delete(f'{ruta}entradas/{tarifa.pk}/')
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertTrue(respuesta.data['archivado'])
        self.assertEqual([p['id'] for p in respuesta.data['productos']], [self.entrada.pk])
        self.assertTrue(Producto.objects.filter(pk=tarifa.pk, eliminado=True, estado=False).exists())
        self.assertEqual(self.cliente.patch(f'{ruta}entradas/{tarifa.pk}/', {'estado': True}, format='json').status_code, 404)
        # La lista de caja ya no contiene la tarifa archivada.
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual([p['id'] for p in self.cliente.get('/api/ventas/').data['productos']], [self.entrada.pk])
        self.cliente.force_authenticate(self.admin)
        respuesta = self.cliente.delete(ruta)
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertTrue(respuesta.data['archivado'])
        self.assertTrue(Atraccion.objects.filter(pk=self.atraccion.pk, estado=False, eliminado=True).exists())
        self.assertEqual(self.cliente.get('/api/atracciones/').data, [])
        # La entrada general no vendida tampoco se borra parcialmente.
        self.assertEqual(Producto.objects.filter(pk__in=[self.entrada.pk, tarifa.pk], eliminado=True, estado=False).count(), 2)
        self.assertEqual(MenuProducto.objects.filter(producto_id__in=[self.entrada.pk, tarifa.pk]).count(), 2)
        self.assertEqual(TicketAtraccion.objects.get().detalle_venta.producto, tarifa)
        self.assertEqual(self.cliente.patch(ruta, {'estado': True}, format='json').status_code, 404)
        # Se puede crear una atracción nueva con el mismo nombre sin modificar tickets anteriores.
        self.assertEqual(self.post('/api/atracciones/', {
            'nombre': self.atraccion.nombre, 'descripcion': 'Nueva', 'estado': True,
        }).status_code, 201)

    def test_cerrar_y_abrir_nueva_caja_misma_jornada(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 201)
        respuesta = self.post('/api/jornadas/', {'accion': 'cerrar', 'monto': 15000})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.jornada.refresh_from_db()
        self.asignacion.refresh_from_db()
        self.assertEqual(self.jornada.estado, 'ACTIVA')
        self.assertEqual(self.asignacion.estado, 'ACTIVA')
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 400)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':2000}).status_code, 200)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':2000}).status_code, 400)
        nueva = Caja.objects.get(jornada=self.jornada, estado='ABIERTA')
        self.assertNotEqual(nueva.pk, self.caja.pk)
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 201)
        self.assertEqual(resumen_caja(self.caja)['total_ventas'], 5000)
        self.assertEqual(resumen_caja(nueva)['total_ventas'], 5000)
        self.assertEqual(resumen_caja(nueva)['efectivo_esperado'], 7000)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'cerrar','monto':7000}).status_code, 200)
        self.assertEqual(len(self.cliente.get('/api/historial-caja/').data), 2)

    def test_jornada_automatica_sin_administrador(self):
        with patch('django.utils.timezone.now', return_value=self.ahora + timedelta(days=1)):
            self.cliente.force_authenticate(self.cajero)
            respuesta = self.cliente.get('/api/jornadas/')
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.data['jornada_general']['estado'], 'ACTIVA')
            self.assertNotEqual(respuesta.data['mi_jornada']['id'], self.jornada.pk)
            self.assertEqual(respuesta.data['mi_jornada']['punto_venta']['id'], self.pos.pk)
            self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':1000}).status_code, 200)
            self.general.refresh_from_db()
            self.assertEqual(self.general.estado, 'CERRADA')

    def test_administrador_no_cierra_dia_anticipadamente(self):
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'cerrar_general'}).status_code, 400)
        self.general.refresh_from_db()
        self.assertEqual(self.general.estado, 'ACTIVA')

    def test_solo_administrador_reasigna_con_caja_cerrada(self):
        self.cliente.force_authenticate(self.cajero)
        panel = self.cliente.get('/api/jornadas/')
        self.assertNotIn('puntos_venta',panel.data)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','punto_id':self.tienda.pk}).status_code,403)
        self.cliente.force_authenticate(self.admin)
        datos = {'accion':'asignar','usuario_id':self.cajero.pk,'punto_id':self.tienda.pk}
        self.assertEqual(self.post('/api/jornadas/',datos).status_code,400)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'cerrar','monto':10000}).status_code,200)
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/',datos).status_code,200)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'abrir','monto':2000}).status_code,200)
        self.assertEqual([p['id'] for p in self.cliente.get('/api/ventas/').data['productos']],[self.peluche.pk])
        self.assertEqual(self.post('/api/ventas/',self.venta()).status_code,400)
        self.assertEqual(self.post('/api/ventas/',self.venta(punto_id=self.tienda.pk,items=[{'producto_id':self.peluche.pk,'cantidad':1}],pagos=[{'medio':'DEBITO','monto':3000}])).status_code,201)
        self.assertNotEqual(Venta.objects.get().caja_id,self.caja.pk)


    def test_cajero_nuevo_sin_asignacion_administrativa(self):
        nuevo = self.crear_usuario('nuevo', 'CAJERO')
        self.cliente.force_authenticate(nuevo)
        respuesta = self.cliente.get('/api/jornadas/')
        self.assertIsNone(respuesta.data['mi_jornada']['punto_venta'])
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':1000}).status_code,400)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','punto_id':self.pos.pk}).status_code,403)
        self.assertEqual(self.cliente.get('/api/ventas/').status_code,400)
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':nuevo.pk,'punto_id':self.pos.pk}).status_code,200)
        self.cliente.force_authenticate(nuevo)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':1000}).status_code,200)
        self.assertTrue(Caja.objects.filter(jornada__usuario=nuevo, estado='ABIERTA').exists())

    def test_cajero_no_asigna_a_terceros_ni_pos_inactivo(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.garzon.pk,'punto_id':self.tienda.pk}).status_code,403)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','usuario_id':self.garzon.pk,'punto_id':self.tienda.pk}).status_code,403)
        self.tienda.estado = False
        self.tienda.save(update_fields=['estado'])
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.cajero.pk,'punto_id':self.tienda.pk}).status_code,400)
        self.assertEqual(AsignacionPuntoVenta.objects.get(jornada=self.jornada, estado='ACTIVA').punto_venta_id, self.pos.pk)
        self.cliente.force_authenticate(self.garzon)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','punto_id':self.pos.pk}).status_code,403)


    def pedido_mesa(self, mesa, cantidad=1, **extras):
        self.cliente.force_authenticate(self.garzon)
        respuesta = self.post('/api/restaurante/', dict(
            accion='pedido', codigo=str(uuid4()), punto_id=self.pos.pk,
            mesa_id=mesa.pk, items=[{'producto_id':self.producto.pk,'cantidad':cantidad}], **extras))
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        return Pedido.objects.order_by('-pk').first()

    def test_traslado_libera_origen_y_conserva_cuenta(self):
        primero = self.pedido_mesa(self.mesa)
        atencion = primero.atencion_id
        self.assertEqual(self.post('/api/restaurante/', {'accion':'liberar','mesa_id':self.mesa.pk}).status_code,400)
        respuesta = self.post('/api/restaurante/', {'accion':'trasladar','mesa_id':self.mesa.pk,'destino_id':self.mesa2.pk,'atencion_id':atencion})
        self.assertEqual(respuesta.status_code,200,respuesta.data)
        self.mesa.refresh_from_db(); self.mesa2.refresh_from_db(); primero.refresh_from_db()
        self.assertEqual(self.mesa.estado,'DISPONIBLE')
        self.assertEqual(self.mesa2.estado,'OCUPADA')
        self.assertEqual(primero.atencion_id,atencion)
        self.assertIsNone(primero.venta_id)
        self.assertEqual(primero.estado,'PENDIENTE')
        segundo = self.pedido_mesa(self.mesa2, 2, atencion_id=atencion)
        self.assertEqual(segundo.atencion_id,atencion)
        mesas = self.cliente.get('/api/restaurante/').data['mesas']
        destino = next(m for m in mesas if m['id']==self.mesa2.pk)
        self.assertEqual(destino['total_cuenta'],15000)
        self.assertEqual(destino['pendiente_cobro'],15000)
        self.assertEqual(destino['cantidad_pedidos'],2)
        self.assertEqual(OrdenPreparacion.objects.count(),2)
        self.assertEqual(self.post('/api/restaurante/', {'accion':'pedido','codigo':str(uuid4()),'punto_id':self.pos.pk,'mesa_id':self.mesa.pk,'atencion_id':atencion,'items':[{'producto_id':self.producto.pk,'cantidad':1}]}).status_code,400)

    def test_cobro_consolidado_y_sin_duplicados(self):
        primero = self.pedido_mesa(self.mesa)
        segundo = self.pedido_mesa(self.mesa,2)
        self.cliente.force_authenticate(self.cajero)
        datos = self.venta(items=[],atencion_id=primero.atencion_id,pedidos_ids=[primero.pk,segundo.pk],pagos=[{'medio':'DEBITO','monto':15000}])
        respuesta = self.post('/api/ventas/', datos)
        self.assertEqual(respuesta.status_code,201,respuesta.data)
        self.assertEqual(Venta.objects.count(),1)
        self.assertEqual(Pago.objects.count(),1)
        self.assertEqual(Pedido.objects.count(),2)
        self.assertEqual(OrdenPreparacion.objects.count(),2)
        self.assertEqual(set(Pedido.objects.values_list('venta_id',flat=True)),{Venta.objects.get().pk})
        self.assertEqual(resumen_caja(self.caja)['total_ventas'],15000)
        self.assertEqual(self.post('/api/ventas/', datos).status_code,201)
        datos['codigo'] = str(uuid4())
        self.assertEqual(self.post('/api/ventas/', datos).status_code,400)
        tercero = self.pedido_mesa(self.mesa)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual([p['id'] for p in self.cliente.get('/api/ventas/').data['pedidos']],[tercero.pk])
        self.assertEqual(self.post('/api/ventas/',self.venta(items=[],pedidos_ids=[tercero.pk],atencion_id=primero.atencion_id)).status_code,201)
        self.assertEqual(resumen_caja(self.caja)['total_ventas'],20000)

    def test_cuenta_desactualizada_o_mezclada_no_se_cobra(self):
        primero = self.pedido_mesa(self.mesa)
        segundo = self.pedido_mesa(self.mesa)
        otro = self.pedido_mesa(self.mesa2)
        self.cliente.force_authenticate(self.cajero)
        for ids in ([primero.pk], [primero.pk, otro.pk], [primero.pk, primero.pk]):
            datos = self.venta(items=[],pedidos_ids=ids,atencion_id=primero.atencion_id,pagos=[{'medio':'DEBITO','monto':5000*len(ids)}])
            self.assertEqual(self.post('/api/ventas/',datos).status_code,400)
        self.assertFalse(Venta.objects.exists())
        self.assertFalse(Pago.objects.exists())
        self.assertEqual(Pedido.objects.filter(venta__isnull=True).count(),3)

    def test_finalizar_atencion_tras_cobro_y_entrega(self):
        primero = self.pedido_mesa(self.mesa)
        segundo = self.pedido_mesa(self.mesa)
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/ventas/',self.venta(items=[],pedidos_ids=[primero.pk,segundo.pk],atencion_id=primero.atencion_id,pagos=[{'medio':'DEBITO','monto':10000}])).status_code,201)
        self.cliente.force_authenticate(self.garzon)
        self.assertEqual(self.post('/api/restaurante/',{'accion':'liberar','mesa_id':self.mesa.pk}).status_code,400)
        for pedido in [primero, segundo]:
            self.cliente.force_authenticate(self.garzon)
            self.assertEqual(self.post('/api/restaurante/',{'accion':'entregar','pedido_id':pedido.pk}).status_code,200)
        self.assertEqual(self.post('/api/restaurante/',{'accion':'liberar','mesa_id':self.mesa.pk,'atencion_id':primero.atencion_id}).status_code,200)
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.estado,'DISPONIBLE')
        primero.atencion.refresh_from_db()
        self.assertEqual(primero.atencion.estado,'CERRADA')
        nuevo = self.pedido_mesa(self.mesa)
        self.assertNotEqual(nuevo.atencion_id,primero.atencion_id)

    def test_autorizacion_precio_no_permite_alterar_monto_cantidad_o_venta(self):
        self.cliente.force_authenticate(self.cajero)
        datos = self.venta(items=[{'producto_id':self.producto.pk,'cantidad':1,'precio':4000}], pagos=[{'medio':'DEBITO','monto':4000}])
        permiso = {'codigo':datos['codigo'], 'punto_id':self.pos.pk, 'producto_id':self.producto.pk, 'cantidad':1, 'precio':4000, 'correo':self.admin.correo, 'clave':'incorrecta'}
        self.assertEqual(self.post('/api/autorizar-precio/', permiso).status_code,403)
        permiso['correo'] = self.cajero.correo
        permiso['clave'] = 'Zebra$420xYb!'
        self.assertEqual(self.post('/api/autorizar-precio/', permiso).status_code,403)
        permiso['correo'] = self.admin.correo
        respuesta = self.post('/api/autorizar-precio/', permiso)
        self.assertEqual(respuesta.status_code,200,respuesta.data)
        item = datos['items'][0]
        item['autorizacion_precio'] = respuesta.data['autorizacion']
        item['precio'] = 3000
        datos['pagos'][0]['monto'] = 3000
        self.assertEqual(self.post('/api/ventas/',datos).status_code,400)
        item['precio'] = 4000
        item['cantidad'] = 2
        datos['pagos'][0]['monto'] = 8000
        self.assertEqual(self.post('/api/ventas/',datos).status_code,400)
        item['cantidad'] = 1
        datos['pagos'][0]['monto'] = 4000
        codigo = datos['codigo']
        datos['codigo'] = str(uuid4())
        self.assertEqual(self.post('/api/ventas/',datos).status_code,400)
        self.assertFalse(Venta.objects.exists())
        datos['codigo'] = codigo
        self.assertEqual(self.post('/api/ventas/',datos).status_code,201)

    def test_efectivo_recibido_obligatorio_y_medios_de_pago(self):
        self.cliente.force_authenticate(self.cajero)
        for pago in [{'medio':'EFECTIVO','monto':5000}, {'medio':'EFECTIVO','monto':5000,'recibido':4000}, {'medio':'DEBITO','monto':5000,'recibido':6000}]:
            self.assertEqual(self.post('/api/ventas/',self.venta(pagos=[pago])).status_code,400)
        self.assertFalse(Venta.objects.exists())
        for medio in ['DEBITO','CREDITO','TRANSFERENCIA']:
            r = self.post('/api/ventas/',self.venta(pagos=[{'medio':medio,'monto':5000}]))
            self.assertEqual(r.status_code,201,r.data)
            self.assertEqual(r.data['vuelto'],0)
        r = self.post('/api/ventas/',self.venta(pagos=[{'medio':'DEBITO','monto':2000},{'medio':'EFECTIVO','monto':3000,'recibido':5000}]))
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['vuelto'],2000)

    def test_cierre_ciego_y_pagos_mixtos(self):
        self.cliente.force_authenticate(self.cajero)
        r=self.post('/api/ventas/', self.venta(pagos=[{'medio':'EFECTIVO','monto':3000,'recibido':20000},{'medio':'DEBITO','monto':2000}]))
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['vuelto'],17000)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'ingreso','monto':2000,'descripcion':'Fondo adicional'}).status_code,200)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'retiro','monto':1000,'descripcion':'Retiro'}).status_code,200)
        caja=self.cliente.get('/api/jornadas/').data['mi_jornada']['caja']
        self.assertNotIn('efectivo_esperado',caja)
        self.assertNotIn('pagos',caja)
        self.assertEqual(self.cliente.get('/api/historial-caja/').data,[])
        r=self.post('/api/jornadas/',{'accion':'cerrar','monto':13900})
        self.assertEqual(r.status_code,200,r.data)
        caja=r.data['mi_jornada']['caja']
        self.assertEqual(caja['efectivo_recibido'],20000)
        self.assertEqual(caja['vuelto_entregado'],17000)
        self.assertEqual(caja['efectivo_esperado'],14000)
        self.assertEqual(caja['diferencia'],-100)
        self.assertEqual(caja['cuadratura'],'FALTANTE')
        self.assertEqual(caja['pagos'],{'EFECTIVO':3000,'DEBITO':2000})
        self.assertEqual(self.cliente.get('/api/historial-caja/').data[0]['diferencia'],-100)

    def test_menus_restaurante_en_misma_venta(self):
        plato=self.crear_producto(self.pos,'Costillar',13000,True)
        self.cliente.force_authenticate(self.cajero)
        r=self.post('/api/ventas/',self.venta(items=[{'producto_id':self.producto.pk,'cantidad':1},{'producto_id':plato.pk,'cantidad':1}],pagos=[{'medio':'EFECTIVO','monto':18000,'recibido':20000}]))
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(Venta.objects.count(),1)
        self.assertEqual(Venta.objects.get().caja_id,self.caja.pk)
        self.assertEqual(Venta.objects.get().detalleventa_set.count(),2)

    def test_cajas_independientes(self):
        otro=self.crear_usuario('cajero2','CAJERO')
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'asignar','usuario_id':otro.pk,'punto_id':self.pos.pk}).status_code,200)
        self.cliente.force_authenticate(otro)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'abrir','monto':2000}).status_code,200)
        self.assertEqual(self.post('/api/ventas/',self.venta()).status_code,201)
        caja2=Caja.objects.get(jornada__usuario=otro)
        self.assertEqual(resumen_caja(caja2)['efectivo_esperado'],7000)
        self.assertEqual(resumen_caja(self.caja)['efectivo_esperado'],10000)
        self.assertEqual(self.post('/api/jornadas/',{'accion':'cerrar','monto':7000}).status_code,200)
        self.caja.refresh_from_db()
        self.assertEqual(self.caja.estado,'ABIERTA')
        self.assertEqual(len(self.cliente.get('/api/historial-caja/').data),1)

    def test_cierre_automatico_pendiente_de_cuadratura(self):
        with patch('django.utils.timezone.now', return_value=hora_cierre(self.general.fecha)+timedelta(seconds=1)):
            cerrar_jornadas_vencidas()
            self.caja.refresh_from_db()
            self.assertEqual(resumen_caja(self.caja)['cuadratura'],'PENDIENTE')
            self.assertIsNone(resumen_caja(self.caja)['diferencia'])

class PruebasCatalogoInicial(TestCase):
    fixtures = ['safari_inicial.json']

    def test_catalogo_precargado_y_fotografias(self):
        from pathlib import Path
        from django.conf import settings
        from ventas.servicios import datos_productos
        self.assertEqual(Rol.objects.count(),3)
        self.assertEqual(PuntoVenta.objects.count(),3)
        self.assertEqual(Mesa.objects.count(),56)
        rest=PuntoVenta.objects.get(tipo='RESTAURANTE')
        atr=PuntoVenta.objects.get(tipo='ATRACCIONES')
        tienda=PuntoVenta.objects.get(tipo='TIENDA')
        self.assertEqual(len(datos_productos(rest)),38)
        self.assertEqual(len(datos_productos(atr)),4)
        self.assertEqual(datos_productos(tienda),[])
        self.assertEqual(set(Menu.objects.filter(punto_venta=rest).values_list('nombre',flat=True)),{'Master Zoo','Mc Safari'})
        for p in Producto.objects.all():
            self.assertTrue(p.imagen.startswith('/imagenes/'))
            self.assertTrue((Path(settings.BASE_DIR)/'frontend/public'/p.imagen.lstrip('/')).is_file(),p.imagen)
