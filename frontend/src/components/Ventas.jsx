import { useEffect, useRef, useState } from 'react'
import { moneda, Numero, Pagos, ResumenPago, resumenPagos, pagoInicial, datosPagos, enviar, codigoOperacion, Mensajes, Comprobante } from './Comun'
import './Operaciones.css'

export default function Ventas({consultarAPI, csrfToken, rol, alCambiarPos, alCambiarPendiente, irACaja}) {
  const [datos, setDatos] = useState(null)
  const [carro, setCarro] = useState([])
  const [busqueda, setBusqueda] = useState('')
  const [menu, setMenu] = useState('')
  const [categoria, setCategoria] = useState('')
  const [consumo, setConsumo] = useState('PARA_LLEVAR')
  const [mesa, setMesa] = useState('')
  const [modalidad, setModalidad] = useState('NORMAL')
  const [trabajador, setTrabajador] = useState('')
  const [pedido, setPedido] = useState(null)
  const [pagos, setPagos] = useState([])
  const [cobrando, setCobrando] = useState(false)
  const [procesando, setProcesando] = useState(false)
  const [error, setError] = useState('')
  const [venta, setVenta] = useState(null)
  const [tarifa, setTarifa] = useState(null)
  const codigo = useRef(null)
  const ocupado = useRef(false)
  const puntoActual = useRef(null)
  const cuerpoCarro = useRef(null)

  async function cargar() {
    try {
      const respuesta = await consultarAPI('/api/ventas/')
      if (puntoActual.current && puntoActual.current !== respuesta.punto.id) {
        setCarro([]); setPedido(null); setCobrando(false); setTarifa(null); setMenu(''); setCategoria(''); setMesa(''); codigo.current = null
        setError('Cambió tu punto de venta. Se limpió la selección anterior.')
      }
      puntoActual.current = respuesta.punto.id
      setDatos(respuesta)
      alCambiarPos?.(respuesta.punto)
    } catch (fallo) {
      setError(fallo.message); setDatos(null)
    }
  }
  useEffect(() => {
    cargar()
    const intervalo = setInterval(() => { if (!ocupado.current) cargar() }, 8000)
    return () => clearInterval(intervalo)
  }, [])

  useEffect(() => {
    alCambiarPendiente?.(Boolean(carro.length || pedido || cobrando || procesando || tarifa))
  }, [carro.length, pedido, cobrando, procesando, tarifa, alCambiarPendiente])

  useEffect(() => () => alCambiarPendiente?.(false), [alCambiarPendiente])

  useEffect(() => {
    if (cuerpoCarro.current) cuerpoCarro.current.scrollTop = 0
  }, [cobrando])

  function agregar(producto, cantidad = 1, confirmado = false) {
    if (cobrando || pedido || !datos.caja || (producto.requiere_confirmacion && !confirmado)) return
    setCarro(actual => {
      const existe = actual.find(p => p.id === producto.id && !p.observaciones && Number(p.precio) === producto.precio)
      if (existe) return actual.map(p => p.linea === existe.linea ? {...p, cantidad: Math.min(p.cantidad + cantidad, 100), confirmacion_tarifa: confirmado || p.confirmacion_tarifa} : p)
      if (actual.length >= 100) return actual
      return [...actual, {...producto, linea: codigoOperacion(), cantidad, precioOriginal: producto.precio, precio: String(producto.precio), observaciones: '', confirmacion_tarifa: confirmado}]
    })
  }
  function abrirTarifas(grupo, preferida = null) {
    if (cobrando || pedido || !datos.caja) return
    const opciones = grupo.opciones
    if (!preferida && opciones.length === 1 && !opciones[0].requiere_confirmacion) {
      agregar(opciones[0]); return
    }
    setTarifa({atraccion_id: grupo.atraccion_id, producto_id: preferida || opciones[0].id})
    if (cuerpoCarro.current) cuerpoCarro.current.scrollTop = 0
  }
  function cambiar(linea, campo, valor) {
    setCarro(actual => actual.map(p => {
      if (p.linea !== linea) return p
      if (campo === 'cantidad' && p.autorizacion_precio && valor !== p.cantidad) {
        return {...p, cantidad: valor, precio: String(p.precioOriginal), autorizacion_precio: ''}
      }
      return {...p, [campo]: valor}
    }).filter(p => p.cantidad > 0))
  }
  function limpiar() {
    setCarro([]); setPedido(null); setCobrando(false); setTarifa(null); setMesa(''); setModalidad('NORMAL'); setTrabajador(''); codigo.current = null
  }
  const total = pedido ? pedido.total : carro.reduce((n, p) => n + p.cantidad * Number(p.precio), 0)
  const pagoValido = modalidad === 'INTERNO_MENSUAL' || resumenPagos(total, pagos).valido

  async function autorizarPrecio(producto, precio, correo, clave) {
    codigo.current = codigo.current || codigoOperacion()
    const codigoActual = codigo.current
    const r = await enviar(consultarAPI, csrfToken, '/api/autorizar-precio/', {
      codigo: codigoActual, punto_id: datos.punto.id, producto_id: producto.id,
      cantidad: producto.cantidad, precio: Number(precio), correo, clave,
    })
    if (codigo.current !== codigoActual) return
    setCarro(actual => actual.map(p => p.linea === producto.linea && p.cantidad === producto.cantidad
      ? {...p, precio, autorizacion_precio: r.autorizacion, autorizadoPor: r.administrador} : p))
  }

  function comenzarCobro() {
    if (tarifa || (!pedido && !carro.length) || total > 2147483647 || carro.some(p => p.precio === '')) return
    setPagos(pagoInicial(total)); setCobrando(true); codigo.current = codigo.current || codigoOperacion()
  }
  async function pagar(evento) {
    evento.preventDefault()
    if (ocupado.current || !pagoValido) return
    ocupado.current = true; setProcesando(true); setError('')
    try {
      const respuesta = await enviar(consultarAPI, csrfToken, '/api/ventas/', {
        codigo: codigo.current, punto_id: datos.punto.id, modalidad, consumo,
        items: pedido ? [] : carro.map(p => ({producto_id: p.id, cantidad: p.cantidad, precio: Number(p.precio), observaciones: p.observaciones, ...(p.confirmacion_tarifa ? {confirmacion_tarifa: true} : {}), ...(p.autorizacion_precio ? {autorizacion_precio: p.autorizacion_precio} : {})})),
        pagos: modalidad === 'INTERNO_MENSUAL' ? [] : datosPagos(pagos),
        ...(pedido ? {pedidos_ids: pedido.ids, ...(pedido.atencion_id ? {atencion_id: pedido.atencion_id} : {})} : {}),
        ...(mesa && !pedido ? {mesa_id: Number(mesa)} : {}),
        ...(modalidad !== 'NORMAL' ? {trabajador_id: Number(trabajador)} : {}),
      })
      setVenta(respuesta); limpiar(); cargar()
    } catch (fallo) {setError(fallo.message)}
    finally {ocupado.current = false; setProcesando(false)}
  }
  if (!datos) return <section className="gestion-productos"><h1>Punto de venta</h1><Mensajes error={error}/><div className="acciones-form"><button className="boton-secundario" onClick={cargar}>Actualizar</button><button className="boton-principal" disabled={!!carro.length || !!pedido || cobrando || procesando || !!tarifa} onClick={irACaja}>Ir a Mi caja</button>{(carro.length > 0 || pedido || cobrando) && <button className="boton-desactivar" disabled={procesando} onClick={() => {if (window.confirm('¿Descartar la selección? Revisa el historial si ya enviaste un pago.')) limpiar()}}>Cancelar venta pendiente</button>}</div></section>
  const visibles = datos.productos.filter(p => (!menu || p.menus.includes(menu)) && (!categoria || p.categoria === categoria))
  const esAtracciones = datos.punto.tipo === 'ATRACCIONES'
  const grupos = []
  if (esAtracciones) {
    for (const p of visibles) {
      let g = grupos.find(g => g.atraccion_id === p.atraccion_id)
      if (!g) {
        g = {atraccion_id:p.atraccion_id, nombre:p.atraccion, imagen:p.imagen_atraccion, opciones:[]}
        grupos.push(g)
      }
      g.opciones.push(p)
    }
    grupos.forEach(g => g.opciones.sort((a,b) => Number(a.requiere_confirmacion)-Number(b.requiere_confirmacion) || a.id-b.id))
  }
  const consulta = busqueda.trim().toLowerCase()
  const productos = esAtracciones ? grupos.filter(g => g.nombre.toLowerCase().includes(consulta) || g.opciones.some(p=>p.nombre.toLowerCase().includes(consulta))) : visibles.filter(p => p.nombre.toLowerCase().includes(consulta))
  const grupoElegido = tarifa && grupos.find(g => g.atraccion_id === tarifa.atraccion_id)
  const cuentas = []
  for (const p of datos.pedidos) {
    const clave = p.atencion_id ? `mesa-${p.atencion_id}` : `pedido-${p.id}`
    let cuenta = cuentas.find(c => c.clave === clave)
    if (!cuenta) {
      cuenta = {clave, atencion_id:p.atencion_id, titulo:p.atencion_id ? `Mesa ${p.mesa || 'sin ubicación'}` : `Pedido N.º ${p.id} · Barra`, ids:[], items:[], total:0}
      cuentas.push(cuenta)
    }
    cuenta.ids.push(p.id)
    cuenta.items.push(...p.items)
    cuenta.total += p.total
  }
  const actual = pedido && cuentas.find(c => c.clave === pedido.clave)
  const cuentaCambio = !!pedido && (!actual || actual.total !== pedido.total || actual.ids.slice().sort().join(',') !== pedido.ids.slice().sort().join(','))
  return <section className="gestion-productos pantalla-ventas">
    <div className="encabezado-productos"><div><h1>POS — {datos.punto.nombre}</h1><p>Caja {datos.caja ? `N.º ${datos.caja}` : 'sin abrir'}</p></div><div className="acciones-form"><button className="boton-secundario" onClick={cargar}>Actualizar</button><button className="boton-secundario" disabled={!!carro.length || !!pedido || cobrando || procesando || !!tarifa} onClick={irACaja}>Mi caja</button></div></div>
    {!cobrando && <Mensajes error={error}/>}
    {venta && <Comprobante venta={venta} cerrar={() => setVenta(null)}/>}
    {!datos.caja && <div className="error">Abre tu caja en «Mi caja» para registrar ventas.</div>}
    {!venta && <div className="pos-grid">
      <div className="pos-catalogo">
        <div className="filtros"><input placeholder="Buscar producto" value={busqueda} onChange={e => setBusqueda(e.target.value)}/>
          <select value={menu} onChange={e => setMenu(e.target.value)}><option value="">Todos los menús</option>{[...new Set(datos.productos.flatMap(p => p.menus))].map(m => <option key={m}>{m}</option>)}</select>
          <select value={categoria} onChange={e => setCategoria(e.target.value)}><option value="">Todas las categorías</option>{[...new Set(datos.productos.map(p => p.categoria))].map(c => <option key={c}>{c}</option>)}</select></div>
        {cuentas.length > 0 && <div className="form-producto"><h3>Cuentas y pedidos pendientes de cobro</h3><div className="acciones-form cuentas-pendientes">{cuentas.map(c => <button key={c.clave} className="boton-secundario" disabled={!!carro.length || cobrando || !datos.caja} onClick={() => {setPedido(c);setError('');codigo.current = null}}>{c.titulo} · {c.ids.length} pedido(s) · {moneda(c.total)}</button>)}</div></div>}
        <div className="catalogo pos-productos">{esAtracciones ? productos.map(g => <button key={g.atraccion_id} className="producto tarjeta-venta" disabled={!datos.caja || cobrando || !!pedido} onClick={() => abrirTarifas(g)}>
          {g.imagen && <img src={g.imagen} alt="" onError={e => {e.currentTarget.style.display = 'none'}}/>}
          <div className="producto-contenido"><span className="categoria">Entradas y tickets</span><h3>{g.nombre}</h3>
          {g.opciones.length > 1 ? <><strong>Desde {moneda(Math.min(...g.opciones.map(p=>p.precio)))}</strong><small>{g.opciones.length} tarifas disponibles</small></> : <>{g.opciones[0].nombre !== g.nombre && <small>{g.opciones[0].nombre}</small>}<strong>{moneda(g.opciones[0].precio)}</strong></>}</div>
          </button>) : productos.map(p => <button key={p.id} className="producto tarjeta-venta" disabled={!datos.caja || cobrando || !!pedido} onClick={() => agregar(p)}>
          {p.imagen && <img src={p.imagen} alt="" onError={e => {e.currentTarget.style.display = 'none'}}/>}<div className="producto-contenido"><span className="categoria">{p.categoria}</span><h3>{p.nombre}</h3><strong>{moneda(p.precio)}</strong></div></button>)}</div>
        {!productos.length && <p className="sin-resultados">No hay productos disponibles en esta selección. Administración puede agregarlos desde el catálogo.</p>}
      </div>
      <div className={`form-producto carro ${cobrando ? 'carro-cobrando' : ''}`}>
        <div className="carro-encabezado"><h2>{cobrando ? 'Proceso de pago' : 'Venta actual'}</h2></div>
        <div className="carro-contenido" ref={cuerpoCarro}>
        {!cobrando && <>
        {tarifa && grupoElegido && <SelectorTarifa key={tarifa.atraccion_id+'-'+tarifa.producto_id} grupo={grupoElegido} preferida={tarifa.producto_id}
          cancelar={()=>setTarifa(null)} agregar={(p,cantidad,verificado)=>{agregar(p,cantidad,verificado);setTarifa(null)}}/>}
        {tarifa && !grupoElegido && <div className="error">La atracción ya no está disponible en esta selección. <button className="boton-secundario" onClick={()=>setTarifa(null)}>Cancelar selección</button></div>}
        {!carro.length && !pedido && !tarifa && <p>Selecciona un producto para comenzar.</p>}
        {pedido && <div><h3>{actual?.titulo || pedido.titulo}</h3><p>Pedidos: {pedido.ids.join(', ')}</p>{pedido.items.map((p, i) => <p key={i}>{p.cantidad} × {p.nombre} · {moneda(p.cantidad * p.precio)}</p>)}</div>}
        {carro.map(p => <article key={p.linea} className="linea-carro"><strong>{p.nombre}</strong>
          <div className="personal-acciones"><button className="boton-secundario" disabled={cobrando} onClick={() => cambiar(p.linea, 'cantidad', p.cantidad - 1)}>−</button><span>{p.cantidad}</span><button className="boton-secundario" disabled={cobrando || p.cantidad >= 100} onClick={() => {if (p.requiere_confirmacion) {const g=grupos.find(g=>g.atraccion_id===p.atraccion_id); if(g) abrirTarifas(g,p.id); else setError('Vuelve a seleccionar la atracción para agregar otra entrada.')} else cambiar(p.linea, 'cantidad', p.cantidad + 1)}}>+</button><strong>{moneda(Number(p.precio) * p.cantidad)}</strong></div>
          <details><summary>Observaciones / precio especial</summary>
            {p.requiere_preparacion && <label>Observaciones<input value={p.observaciones} maxLength={255} onChange={e => cambiar(p.linea, 'observaciones', e.target.value)}/></label>}
            {rol === 'ADMINISTRADOR' ? <label>Precio unitario<Numero value={p.precio} onChange={v => cambiar(p.linea, 'precio', v)}/></label> : <>
              <p>Precio unitario: <strong>{moneda(p.precio)}</strong></p>
              {p.autorizacion_precio && <p className="aviso-producto">Autorizado por {p.autorizadoPor}. Si cambias la cantidad, se restablece el precio normal.</p>}
              <AutorizacionPrecio producto={p} autorizar={autorizarPrecio}/>
              {p.autorizacion_precio && <button type="button" className="boton-secundario" onClick={() => setCarro(actual => actual.map(item => item.linea === p.linea ? {...item, precio:String(item.precioOriginal), autorizacion_precio:''} : item))}>Restablecer precio normal</button>}
            </>}
          </details>
        </article>)}
        {!cobrando && datos.punto.tipo === 'RESTAURANTE' && !pedido && <div className="producto-campos"><label>Consumo<select value={consumo} onChange={e => {setConsumo(e.target.value); setMesa('')}}><option value="PARA_LLEVAR">Para llevar</option><option value="PARA_SERVIR">Para servir</option></select></label>{consumo === 'PARA_SERVIR' && <label>Mesa<select value={mesa} onChange={e => setMesa(e.target.value)}><option value="">Venta rápida / barra</option>{datos.mesas.map(m => <option key={m.id} value={m.id}>{m.identificador} · {m.estado}</option>)}</select></label>}</div>}
        </>}
        {cobrando && <p className="resumen-pago">{pedido ? (actual?.titulo || pedido.titulo) : `${carro.reduce((n, p) => n + p.cantidad, 0)} producto(s)`} · {moneda(total)}</p>}
        {cobrando && <form id="formulario-pago-venta" className="formulario-cobro" onSubmit={pagar}>
          <fieldset disabled={procesando} className="campos-cobro">
            {modalidad !== 'INTERNO_MENSUAL' && <Pagos total={total} pagos={pagos} setPagos={setPagos} mostrarResumen={false}/>}
            <label>Modalidad<select value={modalidad} onChange={e => setModalidad(e.target.value)}><option value="NORMAL">Venta normal</option><option value="INTERNO_INMEDIATO">Consumo interno con pago</option><option value="INTERNO_MENSUAL">Consumo interno mensual</option></select></label>
            {modalidad !== 'NORMAL' && <label>Trabajador<select required value={trabajador} onChange={e => setTrabajador(e.target.value)}><option value="">Seleccionar</option>{datos.trabajadores.map(t => <option key={t.id} value={t.id}>{t.nombre}</option>)}</select></label>}
          </fieldset>
        </form>}

        </div>
        <div className="carro-resumen">
          {cobrando && <Mensajes error={error}/>}
          {cuentaCambio && <div className="error" role="alert">La cuenta cambió. Cancela esta selección y selecciona nuevamente la cuenta. Si ya enviaste un pago, verifica el historial antes de volver a cobrar.</div>}
          <h2>Total: {moneda(total)}</h2>
          {cobrando && modalidad !== 'INTERNO_MENSUAL' && <ResumenPago total={total} pagos={pagos}/>}
          {cobrando && modalidad === 'INTERNO_MENSUAL' && <p>Se registrará como consumo pendiente de pago.</p>}
          {cobrando ? <button type="submit" form="formulario-pago-venta" className="boton-principal" disabled={!datos.caja || procesando || cuentaCambio || !pagoValido || (modalidad !== 'NORMAL' && !trabajador)}>{procesando ? 'Procesando...' : 'Confirmar venta'}</button> :
            <button type="button" className="boton-principal" disabled={!datos.caja || !!tarifa || cuentaCambio || (!carro.length && !pedido) || carro.some(p => p.precio === '') || total > 2147483647} onClick={comenzarCobro}>Pagar</button>}
          {cobrando && <button type="button" className="boton-secundario" disabled={procesando} onClick={() => {setCobrando(false); setError('')}}>Volver al pedido</button>}
          <button type="button" className="boton-secundario" disabled={procesando} onClick={() => {if (!cobrando || window.confirm('¿Cancelar esta selección? Verifica el historial si ya enviaste un pago.')) limpiar()}}>Cancelar venta</button>
        </div>
      </div>
    </div>}
  </section>
}

function SelectorTarifa({grupo, preferida, cancelar, agregar}) {
  const [id, setId] = useState(preferida)
  const [cantidad, setCantidad] = useState(1)
  const [confirmado, setConfirmado] = useState(false)
  const producto = grupo.opciones.find(p=>p.id===id)
  const esEdad = /edad|años|infantil|niñ[oa]|menores?|mayores?/i.test((producto?.nombre || '')+' '+(producto?.descripcion || ''))
  const requisito = esEdad ? 'edad' : 'edad o condición'
  return <section className="selector-tarifa" aria-label="Seleccionar tipo de entrada">
    <div className="tarifa-cabecera">
      {grupo.imagen && <img src={grupo.imagen} alt="" onError={e=>{e.currentTarget.style.display='none'}}/>}
      <div><h3>{grupo.nombre}</h3><p>Seleccionar tipo de entrada</p><strong>Desde {moneda(Math.min(...grupo.opciones.map(p=>p.precio)))}</strong></div>
    </div>
    <fieldset className="tarifa-opciones">
      <legend>Tipo de entrada</legend>
      {grupo.opciones.map(p=><label className="tarifa-opcion" key={p.id}>
        <input type="radio" name={'tarifa-'+grupo.atraccion_id} checked={p.id===id} onChange={()=>{setId(p.id);setConfirmado(false)}}/>
        <span>{p.requiere_confirmacion ? p.nombre : (p.nombre===grupo.nombre?'Entrada general':p.nombre)}</span>
        <strong>{moneda(p.precio)}</strong>
      </label>)}
    </fieldset>
    <div className="tarifa-cantidad"><span>Cantidad</span><button type="button" className="boton-secundario" disabled={cantidad<=1} onClick={()=>{setCantidad(cantidad-1);setConfirmado(false)}} aria-label="Disminuir cantidad">−</button><strong>{cantidad}</strong><button type="button" className="boton-secundario" disabled={cantidad>=100} onClick={()=>{setCantidad(cantidad+1);setConfirmado(false)}} aria-label="Aumentar cantidad">+</button></div>
    {producto?.requiere_confirmacion && <div className="tarifa-requisito">
      <strong>Requisito de tarifa diferenciada</strong>
      <p>{producto.descripcion}</p>
      <label className="opcion-check"><input type="checkbox" checked={confirmado} onChange={e=>setConfirmado(e.target.checked)}/><span>{cantidad===1 ? 'Confirmo que verifiqué el requisito de '+requisito+' del visitante.' : 'Confirmo que verifiqué el requisito de '+requisito+' de todos los visitantes.'}</span></label>
    </div>}
    {!producto && <p role="alert">Selecciona una tarifa disponible.</p>}
    <div className="tarifa-total"><span>Total entrada</span><strong>{moneda((producto?.precio || 0)*cantidad)}</strong></div>
    <div className="acciones-form"><button type="button" className="boton-secundario" onClick={cancelar}>Cancelar</button><button type="button" className="boton-principal" disabled={!producto || (producto.requiere_confirmacion && !confirmado)} onClick={()=>agregar(producto,cantidad,confirmado)}>Agregar a la venta</button></div>
  </section>
}

function AutorizacionPrecio({producto, autorizar}) {
  const [abierto, setAbierto] = useState(false)
  const [precio, setPrecio] = useState('')
  const [correo, setCorreo] = useState('')
  const [clave, setClave] = useState('')
  const [error, setError] = useState('')
  const [ocupado, setOcupado] = useState(false)

  async function confirmar(e) {
    e.preventDefault()
    if (ocupado) return
    setOcupado(true); setError('')
    try {
      await autorizar(producto, precio, correo, clave)
      setAbierto(false); setCorreo('')
    } catch (fallo) {setError(fallo.message)}
    finally {setClave(''); setOcupado(false)}
  }

  if (!abierto) return <button type="button" className="boton-secundario" onClick={() => {setPrecio(String(producto.precio));setError('');setAbierto(true)}}>Solicitar precio especial</button>
  return <form className="autorizacion-precio" onSubmit={confirmar}>
    <fieldset disabled={ocupado} className="campos-cobro">
      <strong>Autorización del administrador</strong>
      <p>{producto.cantidad} × {producto.nombre}</p>
      <label>Nuevo precio unitario<Numero value={precio} onChange={setPrecio}/></label>
      <label>Correo del administrador<input type="email" autoComplete="off" required value={correo} onChange={e => setCorreo(e.target.value)}/></label>
      <label>Contraseña del administrador<input type="password" autoComplete="off" required value={clave} onChange={e => setClave(e.target.value)}/></label>
      <Mensajes error={error}/>
      <button className="boton-principal" type="submit" disabled={ocupado || precio === ''}>{ocupado ? 'Verificando...' : 'Autorizar precio'}</button>
      <button className="boton-secundario" type="button" onClick={() => {setAbierto(false);setClave('');setCorreo('');setError('')}}>Cancelar autorización</button>
    </fieldset>
  </form>
}
