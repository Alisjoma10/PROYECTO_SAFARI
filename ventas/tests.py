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

    def test_rotacion_y_tickets(self):
        self.cliente.force_authenticate(self.admin)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.cajero.pk,'punto_id':self.boleteria.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cajero)
        datos = self.venta(punto_id=self.boleteria.pk, items=[{'producto_id':self.entrada.pk,'cantidad':2}], pagos=[{'medio':'DEBITO','monto':12000}])
        respuesta = self.post('/api/ventas/', datos)
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        self.assertEqual(len(respuesta.data['tickets']), 2)
        self.assertEqual(len({t['codigo'] for t in respuesta.data['tickets']}), 2)
        self.assertTrue(all(t['producto'] == self.entrada.nombre and t['estado'] == 'EMITIDO' for t in respuesta.data['tickets']))
        self.assertEqual(respuesta.data['pagos'], [{'medio': 'DEBITO', 'monto': 12000}])
        self.assertEqual(TicketAtraccion.objects.count(), 2)
        self.assertEqual(Pago.objects.get().caja_id, self.caja.pk)
        self.atraccion.estado=False; self.atraccion.save()
        datos['codigo']=str(uuid4())
        self.assertEqual(self.post('/api/ventas/', datos).status_code, 400)

    def test_pedido_garzon_cocina_caja(self):
        self.cliente.force_authenticate(self.garzon)
        respuesta = self.post('/api/restaurante/', {'accion':'pedido','codigo':str(uuid4()),'punto_id':self.pos.pk,'mesa_id':self.mesa.pk,'items':[{'producto_id':self.producto.pk,'cantidad':1,'observaciones':'Sin tomate'}]})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        pedido=Pedido.objects.get()
        self.assertEqual(self.post('/api/restaurante/', {'accion':'trasladar','mesa_id':self.mesa.pk,'destino_id':self.mesa2.pk}).status_code, 200)
        self.cliente.force_authenticate(self.cocina)
        orden=pedido.ordenpreparacion_set.get()
        self.assertEqual(self.post('/api/restaurante/', {'accion':'preparar','orden_id':orden.pk}).status_code, 200)
        self.assertEqual(self.post('/api/restaurante/', {'accion':'listo','orden_id':orden.pk}).status_code, 200)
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

    def test_cajero_selecciona_pos_y_conserva_caja(self):
        self.cliente.force_authenticate(self.cajero)
        panel = self.cliente.get('/api/jornadas/')
        self.assertEqual(panel.status_code, 200)
        self.assertEqual(len(panel.data['puntos_venta']), 3)
        respuesta = self.post('/api/jornadas/', {'accion': 'seleccionar_pos', 'punto_id': self.tienda.pk})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual(respuesta.data['mi_jornada']['punto_venta']['id'], self.tienda.pk)
        self.assertEqual(respuesta.data['mi_jornada']['caja']['id'], self.caja.pk)
        self.asignacion.refresh_from_db()
        self.assertEqual(self.asignacion.estado, 'FINALIZADA')
        self.assertEqual(AsignacionPuntoVenta.objects.filter(jornada=self.jornada, estado='ACTIVA').count(), 1)
        self.assertEqual(self.post('/api/jornadas/', {'accion': 'seleccionar_pos', 'punto_id': self.tienda.pk}).status_code, 200)
        self.assertEqual(AsignacionPuntoVenta.objects.filter(jornada=self.jornada).count(), 2)
        productos = self.cliente.get('/api/ventas/').data['productos']
        self.assertEqual([p['id'] for p in productos], [self.peluche.pk])
        self.assertEqual(self.post('/api/ventas/', self.venta()).status_code, 400)
        self.assertEqual(self.post('/api/ventas/', self.venta(punto_id=self.tienda.pk, items=[{'producto_id':self.peluche.pk,'cantidad':1}], pagos=[{'medio':'DEBITO','monto':3000}])).status_code, 201)
        self.assertEqual(Venta.objects.get().caja_id, self.caja.pk)

    def test_cajero_nuevo_sin_asignacion_administrativa(self):
        nuevo = self.crear_usuario('nuevo', 'CAJERO')
        self.cliente.force_authenticate(nuevo)
        respuesta = self.cliente.get('/api/jornadas/')
        self.assertIsNone(respuesta.data['mi_jornada']['punto_venta'])
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':1000}).status_code,400)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','punto_id':self.pos.pk}).status_code,200)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'abrir','monto':1000}).status_code,200)
        self.assertTrue(Caja.objects.filter(jornada__usuario=nuevo, estado='ABIERTA').exists())

    def test_cajero_no_asigna_a_terceros_ni_pos_inactivo(self):
        self.cliente.force_authenticate(self.cajero)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'asignar','usuario_id':self.garzon.pk,'punto_id':self.tienda.pk}).status_code,403)
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','usuario_id':self.garzon.pk,'punto_id':self.tienda.pk}).status_code,403)
        self.tienda.estado = False
        self.tienda.save(update_fields=['estado'])
        self.assertEqual(self.post('/api/jornadas/', {'accion':'seleccionar_pos','punto_id':self.tienda.pk}).status_code,400)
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
            orden = pedido.ordenpreparacion_set.get()
            self.cliente.force_authenticate(self.cocina)
            self.assertEqual(self.post('/api/restaurante/',{'accion':'preparar','orden_id':orden.pk}).status_code,200)
            self.assertEqual(self.post('/api/restaurante/',{'accion':'listo','orden_id':orden.pk}).status_code,200)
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
