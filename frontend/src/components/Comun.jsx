import { imprimirVenta, imprimirEntrada } from './Impresion'

export function moneda(valor) {
  return new Intl.NumberFormat('es-CL', {style: 'currency', currency: 'CLP'}).format(valor ?? 0)
}

export function fecha(valor) {
  return valor ? new Date(valor).toLocaleString('es-CL', {timeZone: 'America/Santiago'}) : '—'
}

export function codigoOperacion() {
  return crypto.randomUUID()
}

export function enviar(consultarAPI, csrfToken, ruta, datos, method = 'POST') {
  return consultarAPI(ruta, {
    method, headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrfToken},
    body: JSON.stringify(datos),
  })
}

export function Numero({value, onChange, required = true, max = 2147483647, min = 0, ...rest}) {
  return <input {...rest} type="text" inputMode="numeric" pattern="[0-9]+" maxLength={10}
    value={value} required={required} onChange={e => {
      const texto = e.target.value
      if (/^[0-9]*$/.test(texto) && Number(texto) <= max) onChange(texto)
    }} onBlur={e => {
      e.target.setCustomValidity(value !== '' && Number(value) < min ? `El mínimo es ${min}.` : '')
    }} onInput={e => e.target.setCustomValidity('')} />
}

const mediosPago = [
  ['EFECTIVO', 'Efectivo'], ['DEBITO', 'Débito'],
  ['CREDITO', 'Crédito'], ['TRANSFERENCIA', 'Transferencia'],
]

export function resumenPagos(total, pagos) {
  const aplicado = pagos.reduce((n, p) => n + Number(p.monto), 0)
  const faltante = pagos.reduce((n, p) => n + (p.medio === 'EFECTIVO' ? Math.max(0, Number(p.monto) - Number(p.recibido)) : 0), 0)
  const vuelto = pagos.reduce((n, p) => n + (p.medio === 'EFECTIVO' ? Math.max(0, Number(p.recibido) - Number(p.monto)) : 0), 0)
  const valido = pagos.length > 0 && pagos.length <= 4 && aplicado === total && vuelto <= 2147483647 && pagos.every(p =>
    p.monto !== '' && Number.isInteger(Number(p.monto)) && Number(p.monto) >= (total > 0 ? 1 : 0) &&
    (p.medio !== 'EFECTIVO' || (p.recibido !== '' && Number(p.recibido) >= Number(p.monto))))
  return {aplicado, faltante, vuelto, pendiente: total - aplicado, valido}
}

export function Pagos({total, pagos, setPagos, mostrarResumen = true}) {
  function cambiar(i, campo, valor) {
    setPagos(actual => actual.map((p, j) => i === j ? {...p, [campo]: valor, ...(campo === 'medio' ? {recibido: '', autorizacion: ''} : {})} : p))
  }
  const resumen = resumenPagos(total, pagos)
  return <div className="pagos">
    <h3>Medio de pago</h3>
    {pagos.map((p, i) => <div className="pago-linea" key={i}>
      {pagos.length > 1 && <strong>Pago {i + 1}</strong>}
      <div className="medios-pago" role="group" aria-label={`Medio de pago ${i + 1}`}>
        {mediosPago.map(([medio, nombre]) => <button type="button" key={medio} aria-pressed={p.medio === medio}
          className={p.medio === medio ? 'boton-principal' : 'boton-secundario'} onClick={() => cambiar(i, 'medio', medio)}>{nombre}</button>)}
      </div>
      {pagos.length > 1 ? <label>Monto aplicado<Numero value={p.monto} onChange={v => cambiar(i, 'monto', v)}/></label> : <p className="pago-monto">Monto a cobrar: <strong>{moneda(p.monto)}</strong></p>}
      {p.medio === 'EFECTIVO' ? <>
        <label>Efectivo recibido<Numero placeholder="Ingresa el monto recibido" value={p.recibido} onChange={v => cambiar(i, 'recibido', v)} /></label>
        <button type="button" className="boton-secundario monto-exacto" onClick={() => cambiar(i, 'recibido', p.monto)}>Monto exacto</button>
        {pagos.length > 1 && <small>Vuelto de este pago: {moneda(Math.max(0, Number(p.recibido) - Number(p.monto)))}</small>}
      </> : <label>Código de autorización (opcional)<input maxLength={50} value={p.autorizacion} onChange={e => cambiar(i, 'autorizacion', e.target.value)} /></label>}
      {pagos.length > 1 && <button type="button" className="boton-secundario" onClick={() => setPagos(actual => { const restantes = actual.filter((_, j) => i !== j); return restantes.length === 1 ? [{...restantes[0], monto: String(total)}] : restantes })}>Quitar pago</button>}
    </div>)}
    {pagos.length < 4 && total > 0 && <button type="button" className="boton-secundario" onClick={() => setPagos(actual => [...actual, {medio: 'EFECTIVO', monto: String(Math.max(0, total - resumen.aplicado)), recibido: '', autorizacion: ''}])}>+ Pago mixto / otro medio</button>}
    {mostrarResumen && <ResumenPago total={total} pagos={pagos}/>}
  </div>
}

export function ResumenPago({total, pagos}) {
  const r = resumenPagos(total, pagos)
  return <div className="resumen-importes" aria-live="polite">
    <span>Por pagar: <strong>{moneda(Math.max(0, r.pendiente) + r.faltante)}</strong></span>
    <span>Vuelto: <strong>{moneda(r.valido ? r.vuelto : 0)}</strong></span>
    {r.pendiente < 0 && <small>Los montos aplicados superan el total.</small>}
  </div>
}

export function pagoInicial(total) {
  return [{medio: 'EFECTIVO', monto: String(total), recibido: '', autorizacion: ''}]
}

export function datosPagos(pagos) {
  return pagos.map(p => ({medio: p.medio, monto: Number(p.monto), recibido: p.medio === 'EFECTIVO' ? Number(p.recibido) : Number(p.monto), autorizacion: p.autorizacion}))
}

export function Mensajes({error, mensaje}) {
  return <>{error && <div className="error" role="alert">{error}</div>}{mensaje && <div className="aviso-producto" role="status">{mensaje}</div>}</>
}

export function Comprobante({venta, cerrar}) {
  return <div className="form-producto comprobante">
    <h2>Comprobante de venta N.º {venta.id}</h2><p>{fecha(venta.fecha)} · {venta.pos}</p>
    {venta.items.map((item, i) => <p key={i}>{item.cantidad} × {item.nombre} — {moneda(item.subtotal)}</p>)}
    <h3>Total: {moneda(venta.total)}</h3><p>Estado del pago: {venta.estado_pago}</p>
    {(venta.pagos || []).map((p, i) => <p key={i}>{p.medio}: {moneda(p.monto)}</p>)}
    {venta.vuelto !== undefined && <p>Vuelto: {moneda(venta.vuelto)}</p>}
    <button type="button" className="boton-secundario no-imprimir" onClick={() => imprimirVenta(venta)}>Imprimir comprobante (80 mm)</button>
    {venta.tickets.length > 0 && <div className="no-imprimir"><h3>Tickets de atracciones ({venta.tickets.length})</h3>
      {venta.tickets.map((t, i) => <article className="ticket-digital" key={t.codigo}>
        <h3>Entrada {i+1} — {t.atraccion}</h3>
        {t.producto && t.producto !== t.atraccion && <p>{t.producto}</p>}
        <p>{t.codigo}</p><p>Estado: {t.estado}</p>
        <button type="button" className="boton-secundario" disabled={t.estado !== 'EMITIDO' || venta.estado_pago !== 'PAGADO' || (venta.estado && venta.estado !== 'COMPLETADA')} onClick={() => imprimirEntrada(venta, t)}>Imprimir ticket {i+1}</button>
      </article>)}
    </div>}
    {venta.pedidos.map(id => <p key={id} className="no-imprimir">Pedido de restaurante N.º {id}. Consulte las órdenes en Restaurante.</p>)}
    <div className="acciones-form no-imprimir"><button type="button" className="boton-principal" onClick={cerrar}>Continuar</button></div>
  </div>
}
