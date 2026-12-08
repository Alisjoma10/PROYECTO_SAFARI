import { useEffect, useRef, useState } from 'react'
import { moneda, fecha, enviar, codigoOperacion, Mensajes } from './Comun'
import './Operaciones.css'
import { imprimirPedido } from './Impresion'

export default function Restaurante({consultarAPI, csrfToken, rol}) {
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')
  const [carro, setCarro] = useState([])
  const [mesa, setMesa] = useState('')
  const [atencion, setAtencion] = useState(null)
  const [vista, setVista] = useState('mesas')
  const [consumo, setConsumo] = useState('PARA_SERVIR')
  const [destinos, setDestinos] = useState({})
  const [busqueda, setBusqueda] = useState('')
  const [procesando, setProcesando] = useState(false)
  const ocupado = useRef(false)
  const codigo = useRef(null)
  const cocina = rol === 'COCINA'
  async function cargar() {
    try {setDatos(await consultarAPI('/api/restaurante/'))} catch (fallo) {setError(fallo.message)}
  }
  useEffect(() => {
    cargar()
    const intervalo = setInterval(() => {if (!ocupado.current) cargar()}, 5000)
    return () => clearInterval(intervalo)
  }, [])
  async function operar(accion, extras = {}) {
    if (ocupado.current) return
    ocupado.current = true; setProcesando(true); setError(''); setMensaje('')
    try {
      const respuesta = await enviar(consultarAPI, csrfToken, '/api/restaurante/', {accion, ...extras})
      setDatos(respuesta); setMensaje('Operación registrada.')
      if (accion === 'pedido') {setCarro([]); codigo.current = null; setMesa(''); setAtencion(null); setVista('pedidos')}
    } catch (fallo) {setError(fallo.message)}
    finally {ocupado.current = false; setProcesando(false)}
  }
  function seleccionarMesa(id) {
    setMesa(String(id)); setAtencion(datos.mesas.find(m => String(m.id) === String(id))?.atencion ?? null)
  }
  function agregar(p) {
    setCarro(actual => [...actual, {...p, linea: codigoOperacion(), cantidad: 1, observaciones: ''}])
  }
  function cambiar(linea, campo, valor) {
    setCarro(carro.map(p => p.linea === linea ? {...p, [campo]: valor} : p).filter(p => p.cantidad > 0))
  }
  if (!datos) return <section className="gestion-productos"><h1>{cocina ? 'Cocina' : 'Restaurante'}</h1><Mensajes error={error}/><button className="boton-principal" onClick={cargar}>Actualizar</button></section>
  const garzon = rol === 'MESERO'
  return <section className="gestion-productos"><div className="encabezado-productos"><h1>{cocina ? 'Órdenes de cocina' : 'Mesas y pedidos'}</h1><button className="boton-secundario" onClick={cargar}>Actualizar</button></div><Mensajes error={error} mensaje={mensaje}/>
    {garzon && <nav className="pestanas acciones-form" aria-label="Secciones del garzón">{[['mesas','Mesas'],['nuevo','Nuevo pedido'],['pedidos','Pedidos en curso']].map(([id,nombre]) => <button type="button" key={id} aria-pressed={vista === id} className={vista === id ? 'boton-principal' : 'boton-secundario'} onClick={() => setVista(id)}>{nombre}{id === 'nuevo' && carro.length ? ` (${carro.length})` : ''}</button>)}</nav>}
    {!cocina && (!garzon || vista === 'mesas') && <><h2>Mesas</h2><div className="mesas-grid">{datos.mesas.filter(m => m.estado !== 'INACTIVA').map(m => <article className="form-producto mesa-card" key={m.id}><h3>{m.identificador}</h3><small>{m.pos} · {m.capacidad} personas</small><p>{m.estado}{m.desde && ` desde ${fecha(m.desde)}`}</p>
      {m.atencion && <><p>{m.cantidad_pedidos} pedido(s) · Consumo: {moneda(m.total_cuenta)}</p><strong>Pendiente de cobro: {moneda(m.pendiente_cobro)}</strong></>}
      {garzon && <button className="boton-principal" disabled={procesando || (carro.length > 0 && (mesa !== String(m.id) || atencion !== m.atencion))} onClick={() => {seleccionarMesa(m.id);setConsumo('PARA_SERVIR');setVista('nuevo')}}>{m.atencion ? 'Agregar pedido' : 'Nuevo pedido'}</button>}
      {m.estado === 'DISPONIBLE' ? <button disabled={procesando} className="boton-principal" onClick={() => operar('ocupar', {mesa_id:m.id})}>Ocupar</button> : <><select value={destinos[m.id] || ''} onChange={e => setDestinos({...destinos, [m.id]: e.target.value})}><option value="">Trasladar a...</option>{datos.mesas.filter(d => d.punto_venta === m.punto_venta && d.estado === 'DISPONIBLE').map(d => <option key={d.id} value={d.id}>{d.identificador}</option>)}</select><button disabled={procesando || !destinos[m.id]} className="boton-secundario" onClick={() => operar('trasladar', {mesa_id:m.id, atencion_id:m.atencion, destino_id:Number(destinos[m.id])})}>Trasladar</button><button disabled={procesando || !m.puede_finalizar} className="boton-secundario" onClick={() => {if(window.confirm('¿Finalizar la atención y liberar la mesa?')) operar('liberar', {mesa_id:m.id, atencion_id:m.atencion})}}>Finalizar atención</button></>}</article>)}</div></>}
      {garzon && vista === 'nuevo' && <div className="pos-grid"><div><h2>Nuevo pedido</h2><input placeholder="Buscar producto" value={busqueda} onChange={e => setBusqueda(e.target.value)}/><div className="catalogo pos-productos">{datos.productos.filter(p => p.nombre.toLowerCase().includes(busqueda.toLowerCase())).map(p => <button className="producto tarjeta-venta" key={p.id} onClick={() => agregar(p)} disabled={procesando || carro.length >= 100}>{p.imagen && <img src={p.imagen} alt=""/>}<div className="producto-contenido"><strong>{p.nombre}</strong><p>{moneda(p.precio)}</p></div></button>)}</div></div>
        <form className="form-producto carro" onSubmit={e => {e.preventDefault(); codigo.current ||= codigoOperacion(); operar('pedido', {codigo:codigo.current, punto_id:datos.puntos[0].id, consumo, ...(mesa ? {mesa_id:Number(mesa), atencion_id:atencion} : {}), items:carro.map(p => ({producto_id:p.id, cantidad:p.cantidad, observaciones:p.observaciones}))})}}><h2>Pedido actual</h2><fieldset className="producto-campos" disabled={procesando}><label>Consumo<select value={consumo} onChange={e => {setConsumo(e.target.value);setMesa('');setAtencion(null)}}><option value="PARA_SERVIR">Para servir</option><option value="PARA_LLEVAR">Para llevar</option></select></label>{consumo === 'PARA_SERVIR' && <label>Mesa<select required value={mesa} onChange={e => seleccionarMesa(e.target.value)}><option value="">Seleccionar</option>{datos.mesas.filter(m => m.estado !== 'INACTIVA').map(m => <option value={m.id} key={m.id}>{m.identificador} · {m.estado}</option>)}</select></label>}
          {carro.map(p => <div key={p.linea} className="campo-completo linea-carro"><strong>{p.nombre}</strong><div className="personal-acciones"><button type="button" className="boton-secundario" onClick={() => cambiar(p.linea,'cantidad',p.cantidad-1)}>−</button>{p.cantidad}<button type="button" className="boton-secundario" disabled={p.cantidad >= 100} onClick={() => cambiar(p.linea,'cantidad',p.cantidad+1)}>+</button></div>{p.requiere_preparacion && <label>Observaciones<input maxLength={255} value={p.observaciones} onChange={e => cambiar(p.linea,'observaciones',e.target.value)}/></label>}</div>)}
          <strong>Total: {moneda(carro.reduce((n,p) => n+p.precio*p.cantidad,0))}</strong><button className="boton-principal" disabled={!carro.length || procesando}>Enviar pedido</button></fieldset></form></div>}
    {(cocina || !garzon || vista === 'pedidos') && <><h2>{cocina ? 'Preparación pendiente' : 'Pedidos en curso'}</h2><div className="catalogo">{datos.pedidos.map(p => <article className="form-producto" key={p.id}><h3>Pedido #{p.id} · {p.mesa || 'Barra'}</h3><p>{fecha(p.fecha)} · {p.tipo_consumo}</p><strong>{p.estado}</strong>{!cocina && <p>{p.venta_id ? 'Cobrado / registrado' : 'Pendiente de cobro'} · {moneda(p.total)}</p>}
      {p.ordenes.filter(o => !cocina || o.destino === 'COCINA').map(o => <div key={o.id} className="ticket-digital"><h4>{o.destino} — {o.estado}</h4>{o.items.map((d,i) => <p key={i}>{d.cantidad} × {d.nombre}{d.observaciones && <strong> · {d.observaciones}</strong>}</p>)}
        <button type="button" className="boton-secundario no-imprimir" onClick={() => imprimirPedido(p, o)}>Imprimir orden de {o.destino.toLowerCase()}</button>
        {(rol === 'ADMINISTRADOR' || cocina || (rol === 'CAJERO' && o.destino === 'BARRA')) && o.estado !== 'LISTO' && <button className="boton-principal" disabled={procesando} onClick={() => operar(o.estado === 'PENDIENTE' ? 'preparar' : 'listo',{orden_id:o.id})}>{o.estado === 'PENDIENTE' ? 'Iniciar preparación' : 'Marcar listo'}</button>}</div>)}
      {!cocina && p.estado === 'LISTO' && <button className="boton-principal" disabled={procesando} onClick={() => operar('entregar',{pedido_id:p.id})}>Confirmar entrega</button>}
      {!cocina && p.estado === 'PENDIENTE' && !p.venta_id && <button className="boton-desactivar" disabled={procesando} onClick={() => {if(window.confirm('¿Cancelar pedido?')) operar('cancelar',{pedido_id:p.id})}}>Cancelar pedido</button>}
      {!cocina && <button type="button" className="boton-secundario no-imprimir" onClick={() => imprimirPedido(p)}>Imprimir detalle (80 mm)</button>}</article>)}</div>{!datos.pedidos.length && <p>No hay pedidos pendientes.</p>}</>}
  </section>
}
