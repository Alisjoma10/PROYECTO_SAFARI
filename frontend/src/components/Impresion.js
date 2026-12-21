const moneda = valor => new Intl.NumberFormat('es-CL', {style: 'currency', currency: 'CLP'}).format(valor ?? 0)
const fecha = valor => valor ? new Date(valor).toLocaleString('es-CL', {timeZone: 'America/Santiago'}) : '—'

// La impresora utiliza el tamaño de papel configurado en su controlador.
// Se dejan 4 mm por lado para el área no imprimible del rollo de 80 mm.
const estilos = `
  @page { margin: 0; }
  * { box-sizing: border-box; }
  body { margin: 0; color: #000; font: 12px/1.4 Arial, sans-serif; background: #eee; }
  .papel { width: 80mm; max-width: 100%; padding: 4mm; margin: 12px auto; background: white; overflow-wrap: anywhere; }
  h1, h2, p { margin: 0 0 5px; }
  h1 { font-size: 16px; text-align: center; }
  h2 { font-size: 14px; text-align: center; }
  .centro { text-align: center; }
  .codigo { text-align: center; font: bold 13px/1.5 monospace; overflow-wrap: anywhere; }
  .separador { border: 0; border-top: 1px dashed black; margin: 8px 0; }
  .fila { display: flex; justify-content: space-between; align-items: flex-start; gap: 6px; margin: 0 0 5px; break-inside: avoid; }
  .fila span:first-child { min-width: 0; }
  .fila span:last-child { flex-shrink: 0; text-align: right; }
  .total { font-size: 15px; font-weight: bold; }
  .detalle { font-size: 11px; margin-left: 8px; }
  .acciones { margin: 12px auto; display: flex; justify-content: center; gap: 8px; }
  button { min-height: 44px; padding: 10px 16px; cursor: pointer; font: inherit; }
  @media print {
    body { background: white; }
    .papel { margin: 0 auto; }
    .acciones { display: none; }
  }
`

export function imprimirTermico(titulo, lineas) {
  const ventana = window.open('', '_blank', 'width=420,height=650')
  if (!ventana) {
    window.alert('Permite las ventanas emergentes del sistema para imprimir.')
    return
  }
  ventana.opener = null
  const doc = ventana.document
  doc.open()
  doc.write('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head><body></body></html>')
  doc.close()
  doc.title = titulo
  const style = doc.createElement('style')
  style.textContent = estilos
  doc.head.appendChild(style)
  const papel = doc.createElement('main')
  papel.className = 'papel'
  doc.body.appendChild(papel)

  function texto(etiqueta, contenido, clase = '', padre = papel) {
    const elemento = doc.createElement(etiqueta)
    elemento.textContent = String(contenido ?? '')
    elemento.className = clase
    padre.appendChild(elemento)
    return elemento
  }

  texto('h1', 'PARQUE SAFARI')
  texto('h2', titulo)
  for (const linea of lineas) {
    if (linea.tipo === 'separador') {
      texto('hr', '', 'separador')
    } else if (linea.valor !== undefined) {
      const fila = texto('div', '', `fila ${linea.clase || ''}`)
      texto('span', linea.texto, '', fila)
      texto('span', linea.valor, '', fila)
    } else {
      texto('p', linea.texto, linea.clase || '')
    }
  }
  const acciones = texto('div', '', 'acciones', doc.body)
  const boton = texto('button', 'Imprimir', '', acciones)
  boton.onclick = () => ventana.print()
  texto('button', 'Cerrar', '', acciones).onclick = () => ventana.close()
  ventana.focus()
  ventana.requestAnimationFrame(() => ventana.requestAnimationFrame(() => ventana.print()))
}

export function imprimirVenta(venta) {
  const lineas = [
    {texto: `Venta N.º ${venta.id}`},
    {texto: fecha(venta.fecha)},
    {texto: `POS: ${venta.pos}`},
    {tipo: 'separador'},
  ]
  for (const item of venta.items) {
    lineas.push({texto: item.nombre}, {texto: `${item.cantidad} × ${moneda(item.precio)}`, valor: moneda(item.subtotal)})
  }
  lineas.push({tipo: 'separador'}, {texto: 'TOTAL', valor: moneda(venta.total), clase: 'total'})
  for (const pago of (venta.pagos || [])) {
    lineas.push({texto: pago.medio, valor: moneda(pago.monto)})
  }
  lineas.push({texto: 'Estado del pago', valor: venta.estado_pago})
  if (venta.vuelto !== undefined) lineas.push({texto: 'Vuelto', valor: moneda(venta.vuelto)})
  if (venta.estado && venta.estado !== 'COMPLETADA') lineas.push({texto: `Estado de venta: ${venta.estado}`})
  if (venta.tickets?.length) lineas.push({texto: `Entradas asociadas: ${venta.tickets.length}`})
  lineas.push({tipo: 'separador'}, {texto: 'Comprobante interno de venta', clase: 'centro'}, {texto: 'No es una boleta tributaria electrónica', clase: 'centro'})
  imprimirTermico('COMPROBANTE DE VENTA', lineas)
}

export function imprimirEntrada(venta, ticket) {
  if (ticket.estado !== 'EMITIDO' || venta.estado_pago !== 'PAGADO' || (venta.estado && venta.estado !== 'COMPLETADA')) {
    window.alert('Esta entrada no está habilitada para impresión.')
    return
  }
  imprimirTermico('ENTRADA A ATRACCIÓN', [
    {tipo: 'separador'},
    {texto: ticket.atraccion, clase: 'centro total'},
    ...(ticket.producto && ticket.producto !== ticket.atraccion ? [{texto: ticket.producto, clase: 'centro'}] : []),
    {texto: 'Cantidad: 1 entrada', clase: 'centro'},
    {tipo: 'separador'},
    {texto: 'Código de entrada', clase: 'centro'},
    {texto: ticket.codigo, clase: 'codigo'},
    {texto: `Venta N.º ${venta.id}`, clase: 'centro'},
    {texto: `Emisión: ${fecha(ticket.fecha || venta.fecha)}`, clase: 'centro'},
    {tipo: 'separador'},
    {texto: 'Conserve este ticket para su ingreso.', clase: 'centro'},
  ])
}

export function imprimirPedido(pedido, orden = null) {
  const lineas = [
    {texto: `Pedido N.º ${pedido.id}`},
    ...(orden ? [{texto: `Orden N.º ${orden.id}`}]: []),
    {texto: fecha(pedido.fecha)},
    {texto: `Mesa: ${pedido.mesa || 'Barra'}`},
    {texto: pedido.tipo_consumo === 'PARA_SERVIR' ? 'Para servir' : 'Para llevar'},
    {texto: `Estado: ${orden ? orden.estado : pedido.estado}`},
    {tipo: 'separador'},
  ]
  for (const item of (orden ? orden.items : pedido.items)) {
    lineas.push(orden
      ? {texto: `${item.cantidad} × ${item.nombre}`}
      : {texto: `${item.cantidad} × ${item.nombre}`, valor: moneda(item.cantidad * item.precio)})
    if (item.observaciones) lineas.push({texto: `Obs.: ${item.observaciones}`, clase: 'detalle'})
  }
  if (!orden) lineas.push({tipo: 'separador'}, {texto: 'TOTAL PEDIDO', valor: moneda(pedido.total), clase: 'total'},
    {texto: pedido.venta_id ? `Venta asociada: N.º ${pedido.venta_id}` : 'Pendiente de cobro'},
    {texto: 'Detalle de pedido — no es comprobante de pago'})
  imprimirTermico(orden ? `ORDEN ${orden.destino}` : 'DETALLE DE PEDIDO', lineas)
}

export function imprimirCierre(caja) {
  if (caja.estado !== 'CERRADA') return
  const valor = n => n == null ? 'No registrado' : moneda(n)
  imprimirTermico('RESUMEN DE CIERRE DE CAJA', [
    {texto: 'Caja N.º ' + caja.id},
    {texto: 'Cajero: ' + caja.usuario},
    {texto: 'POS: ' + (caja.puntos || []).join(', ')},
    {texto: 'Apertura: ' + fecha(caja.fecha_apertura || caja.fecha)},
    {texto: 'Cierre: ' + fecha(caja.fecha_cierre)},
    {texto: 'Tipo de cierre: ' + caja.tipo_cierre},
    {tipo: 'separador'},
    {texto: 'Total vendido', valor: moneda(caja.total_ventas)},
    {texto: 'Ventas registradas', valor: String(caja.ventas)},
    {texto: 'RECAUDACIÓN POR MEDIO', clase: 'centro total'},
    ...[['EFECTIVO','Efectivo (neto)'],['DEBITO','Débito'],['CREDITO','Crédito'],['TRANSFERENCIA','Transferencia']].map(([m,t])=>({texto:t,valor:moneda(caja.pagos?.[m] || 0)})),
    {texto: 'Total recaudado', valor: moneda(caja.total_recaudado), clase: 'total'},
    {tipo: 'separador'},
    {texto: 'CUADRATURA DE EFECTIVO', clase: 'centro total'},
    {texto: 'Monto de apertura', valor: moneda(caja.monto_inicial)},
    {texto: 'Efectivo recibido', valor: valor(caja.efectivo_recibido)},
    {texto: 'Vuelto entregado', valor: valor(caja.vuelto_entregado)},
    {texto: 'Efectivo neto', valor: moneda(caja.efectivo_neto)},
    {texto: 'Otros ingresos', valor: moneda(caja.ingresos)},
    {texto: 'Retiros', valor: moneda(caja.retiros)},
    {texto: 'Efectivo esperado', valor: moneda(caja.efectivo_esperado), clase: 'total'},
    {texto: 'Efectivo declarado', valor: valor(caja.monto_final)},
    {texto: 'Diferencia', valor: valor(caja.diferencia)},
    {tipo: 'separador'},
    {texto: caja.cuadratura === 'PENDIENTE' ? 'PENDIENTE DE CUADRATURA FÍSICA' : caja.cuadratura === 'CUADRADA' ? 'CAJA CUADRADA' : caja.cuadratura, clase: 'centro total'},
    {texto: '________________________', clase: 'centro'},
    {texto: 'Firma del cajero', clase: 'centro'},
  ])
}
