import { useEffect, useRef, useState } from 'react'
import './Catalogo.css'
import './Personal.css'

const formatoPrecio = valor =>
  new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
  }).format(valor)

export default function Jornadas({
  consultarAPI,
  csrfToken,
  rol,
  alCambiarPos,
}) {

  const [datos, setDatos] = useState(null)
  const [selecciones, setSelecciones] = useState({})
  const [miSeleccion, setMiSeleccion] = useState('')
  const [monto, setMonto] = useState('')
  const [motivo, setMotivo] = useState('')
  const [montoMovimiento, setMontoMovimiento] = useState('')
  const [procesando, setProcesando] = useState(false)
  const [asignando, setAsignando] = useState(null)
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')
  const bloqueo = useRef(false)

  useEffect(() => {

    consultarAPI('/api/jornadas/')
      .then(respuesta => {
        setDatos(respuesta)
        alCambiarPos?.(respuesta.mi_jornada?.punto_venta || null)
      })
      .catch(fallo => setError(fallo.message))

  }, [consultarAPI])

  async function actualizar() {

    setError('')

    try {
      const respuesta = await consultarAPI('/api/jornadas/')
      setDatos(respuesta)
      alCambiarPos?.(respuesta.mi_jornada?.punto_venta || null)
    } catch (fallo) {
      setError(fallo.message)
    }
  }

  async function operar(accion, adicionales = {}) {

    if (bloqueo.current) return
    bloqueo.current = true
    setProcesando(true)
    setAsignando(accion === 'asignar' ? adicionales.usuario_id : null)
    setError('')
    setMensaje('')

    try {

      const respuesta = await consultarAPI(
        '/api/jornadas/',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
          },
          body: JSON.stringify({
            accion,
            ...adicionales,
          }),
        }
      )

      setDatos(respuesta)
      alCambiarPos?.(respuesta.mi_jornada?.punto_venta || null)
      setMiSeleccion('')
      setMonto('');setMotivo('');setMontoMovimiento('')
      if (accion === 'asignar') {
        setSelecciones(anterior => {
          const nuevas = {...anterior}
          delete nuevas[adicionales.usuario_id]
          return nuevas
        })
        setMensaje('Punto de venta asignado correctamente.')
      } else if (accion === 'seleccionar_pos') {
        setMensaje('Punto de venta actualizado. Tu caja se conserva.')
      } else {
        setMensaje('Operación realizada correctamente.')
      }

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      bloqueo.current = false
      setProcesando(false)
      setAsignando(null)
    }
  }

  if (!datos) {
    return <p>{error || 'Cargando información...'}</p>
  }

  const general = datos.jornada_general
  const activa = general?.estado === 'ACTIVA'
  const jornada = datos.mi_jornada
  const caja = jornada?.caja
  const cajaAbierta = caja?.estado === 'ABIERTA'
  const administrador = rol === 'ADMINISTRADOR'

  return (

    <section className="gestion-productos">

      <div className="encabezado-productos">

        <h1>
          {administrador
            ? 'Jornadas y asignaciones'
            : 'Mi caja'}
        </h1>

        <button
          className="boton-secundario"
          onClick={actualizar}
          disabled={procesando}
        >
          Actualizar
        </button>

      </div>

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      {mensaje && (
        <div className="aviso-producto" role="status">
          {mensaje}
        </div>
      )}

      <div className="indicadores">

        <div className="indicador">
          <span>Fecha de jornada</span>
          <strong>{general?.fecha || 'Sin iniciar'}</strong>
        </div>

        <div className="indicador">
          <span>Estado general</span>
          <strong>{general?.estado || 'Pendiente'}</strong>
        </div>

        <div className="indicador">
          <span>Cierre automático</span>
          <strong>23:59</strong>
        </div>

      </div>

      {administrador && (

        <>

          <p>La jornada comercial se inicia automáticamente y finaliza a las 23:59. Cerrar una caja no cierra la jornada ni modifica el POS asignado.</p>
          <h2>Supervisión de trabajadores</h2>
          <p>Los cajeros pueden elegir su POS sin esperar al administrador. Puedes reasignarlos si es necesario.</p>

          <div className="tabla-personal-contenedor">

            <table className="tabla-personal">

              <thead>
                <tr>
                  <th>Trabajador</th>
                  <th>Jornada</th>
                  <th>Caja</th>
                  <th>POS actual</th>
                  <th>Asignar POS</th>
                </tr>
              </thead>

              <tbody>

                {datos.cajeros.map(cajero => {

                  const j = cajero.jornada

                  const seleccionado =
                    selecciones[cajero.id] ?? String(j?.punto_venta?.id || '')
                  const asignado = Boolean(j?.punto_venta) && seleccionado === String(j.punto_venta.id) && j.estado === 'ACTIVA'
                  const puntos = datos.puntos_venta.filter(p => cajero.rol !== 'MESERO' || p.tipo === 'RESTAURANTE')

                  return (

                    <tr key={cajero.id}>

                      <td>{cajero.nombre} · {cajero.rol}</td>

                      <td>
                        {j?.estado || 'Sin ingresar'}
                      </td>

                      <td>
                        {j?.caja?.estado || 'Sin abrir'}{j?.cajas_cerradas > 0 && <small> · {j.cajas_cerradas} cierre(s)</small>}
                      </td>

                      <td>
                        {j?.punto_venta?.nombre || 'Sin asignar'}
                      </td>

                      <td>

                        <div className="personal-acciones">

                          <select
                            value={seleccionado}
                            disabled={procesando || !activa}
                            onChange={e =>
                              setSelecciones(anterior => ({
                                ...anterior,
                                [cajero.id]: e.target.value,
                              }))
                            }
                          >

                            <option value="">
                              Seleccionar POS
                            </option>

                            {puntos.map(punto => (

                              <option
                                key={punto.id}
                                value={punto.id}
                              >
                                {punto.nombre}
                              </option>

                            ))}

                          </select>

                          <button
                            className={asignado ? 'boton-secundario pos-asignado' : 'boton-principal'}
                            disabled={
                              !seleccionado ||
                              !activa ||
                              procesando ||
                              asignado
                            }
                            onClick={() =>
                              operar('asignar', {
                                usuario_id: cajero.id,
                                punto_id: Number(seleccionado),
                              })
                            }
                          >
                            {asignando === cajero.id ? 'Asignando...' : asignado ? '✓ Asignado' : j?.punto_venta ? 'Reasignar' : 'Asignar'}
                          </button>

                        </div>

                      </td>

                    </tr>
                  )
                })}

              </tbody>

            </table>

          </div>

        </>
      )}

      {!administrador && (

        <>

          {!jornada && general?.estado !== 'CERRADA' && (

            <button
              className="boton-principal"
              onClick={() => operar('ingresar')}
              disabled={procesando}
            >
              Incorporarme a la jornada
            </button>

          )}

          <div className="form-producto no-imprimir">
            <h2>Mi punto de venta</h2>
            <p>POS actual: <strong>{jornada?.punto_venta?.nombre || 'Sin seleccionar'}</strong></p>
            <p>Selecciona dónde trabajarás. Puedes cambiar de POS sin cerrar tu caja.</p>
            <div className="selector-pos" role="group" aria-label="Puntos de venta disponibles">
              {(datos.puntos_venta || []).map(punto => (
                <button key={punto.id} type="button"
                  className={'opcion-pos ' + ((miSeleccion || String(jornada?.punto_venta?.id || '')) === String(punto.id) ? 'pos-elegido' : '')}
                  aria-pressed={(miSeleccion || String(jornada?.punto_venta?.id || '')) === String(punto.id)}
                  disabled={procesando || !activa}
                  onClick={() => setMiSeleccion(String(punto.id))}>
                  <strong>{punto.nombre}</strong>
                  <small>{punto.tipo === 'RESTAURANTE' ? 'Restaurante' : punto.tipo === 'ATRACCIONES' ? 'Atracciones' : 'Tienda'}</small>
                </button>
              ))}
            </div>
            <button className="boton-principal" disabled={procesando || !activa || !miSeleccion || miSeleccion === String(jornada?.punto_venta?.id || '')}
              onClick={() => operar('seleccionar_pos', {punto_id: Number(miSeleccion)})}>
              {procesando ? 'Guardando...' : jornada?.punto_venta ? 'Confirmar cambio de POS' : 'Ingresar al punto de venta'}
            </button>
          </div>

          <h2>Estado de mi caja</h2>

          <p>{caja?.estado || 'Sin abrir'}</p>

          {caja && (

            <div className="indicadores">

              <div className="indicador">
                <span>Número de caja</span>
                <strong>{caja.id}</strong>
              </div>

              <div className="indicador">
                <span>Monto inicial</span>
                <strong>
                  {formatoPrecio(caja.monto_inicial)}
                </strong>
              </div>

              <div className="indicador">
                <span>Monto final declarado</span>
                <strong>
                  {caja.monto_final === null
                    ? 'No informado'
                    : formatoPrecio(caja.monto_final)}
                </strong>
              </div>

            </div>

          )}

          {caja && <div className="form-producto comprobante"><h2>Resumen de caja</h2><p>Ventas: {caja.ventas} · {formatoPrecio(caja.total_ventas)}</p>{Object.entries(caja.pagos || {}).map(([medio,total])=><p key={medio}>{medio}: {formatoPrecio(total)}</p>)}<p>Ingresos: {formatoPrecio(caja.ingresos)} · Retiros: {formatoPrecio(caja.retiros)}</p><h3>Efectivo esperado: {formatoPrecio(caja.efectivo_esperado)}</h3><p>Diferencia: {caja.diferencia===null?'Sin cuadratura física':formatoPrecio(caja.diferencia)}</p><button className="boton-secundario no-imprimir" onClick={()=>window.print()}>Imprimir resumen</button></div>}
          {activa && caja?.estado==='ABIERTA' && <div className="form-producto"><h2>Movimientos de efectivo</h2><div className="producto-campos"><label>Monto<input type="text" inputMode="numeric" pattern="[0-9]+" maxLength={10} value={montoMovimiento} onChange={e=>{if(/^[0-9]*$/.test(e.target.value)&&Number(e.target.value)<=2147483647)setMontoMovimiento(e.target.value)}}/></label><label>Motivo<input maxLength={255} value={motivo} onChange={e=>setMotivo(e.target.value)}/></label><button className="boton-secundario" disabled={procesando||!motivo.trim()||Number(montoMovimiento)<=0} onClick={()=>operar('ingreso',{monto:Number(montoMovimiento),descripcion:motivo})}>Registrar ingreso</button><button className="boton-secundario" disabled={procesando||!motivo.trim()||Number(montoMovimiento)<=0} onClick={()=>operar('retiro',{monto:Number(montoMovimiento),descripcion:motivo})}>Registrar retiro</button></div></div>}
          {activa &&
            jornada?.estado === 'ACTIVA' && (

              <div className="form-producto">

                <h2>
                  {cajaAbierta ? 'Cerrar caja' : caja ? 'Abrir nueva caja' : 'Abrir caja'}
                </h2>

                <div className="producto-campos">

                  <label>

                    {cajaAbierta
                      ? 'Efectivo contado'
                      : 'Monto inicial (CLP)'}

                    <input
                      type="text"
                      inputMode="numeric"
                      pattern="[0-9]+"
                      maxLength={10}
                      value={monto}
                      onChange={e => {

                        if (/^[0-9]*$/.test(e.target.value)) {
                          setMonto(e.target.value)
                        }

                      }}
                    />

                  </label>

                  <button
                    className="boton-principal"
                    disabled={
                      procesando ||
                      monto === '' || (!cajaAbierta && !jornada.punto_venta) ||
                      Number(monto) > 2147483647
                    }
                    onClick={() => {

                      if (cajaAbierta && !window.confirm(
                        '¿Deseas cerrar tu caja?'
                      )) {
                        return
                      }

                      operar(
                        cajaAbierta ? 'cerrar' : 'abrir',
                        monto === ''
                          ? {}
                          : { monto: Number(monto) }
                      )

                    }}
                  >

                    {cajaAbierta ? 'Cerrar caja' : caja ? 'Abrir nueva caja' : 'Abrir caja'}

                  </button>

                </div>

              </div>

          )}

          {caja?.estado === 'CERRADA' && (

            <div className="aviso-producto">

              Caja cerrada mediante cierre
              {' '}
              {caja.tipo_cierre.toLowerCase()}.
              {' '}
              {activa ? 'Puedes abrir una nueva caja para continuar vendiendo. Consulta los cierres anteriores en Historial de cajas.' : 'El día comercial ha finalizado.'}

            </div>

          )}

        </>
      )}

    </section>
  )
}