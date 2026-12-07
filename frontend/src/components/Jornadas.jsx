import { useEffect, useState } from 'react'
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
}) {

  const [datos, setDatos] = useState(null)
  const [selecciones, setSelecciones] = useState({})
  const [monto, setMonto] = useState('')
  const [procesando, setProcesando] = useState(false)
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')

  useEffect(() => {

    consultarAPI('/api/jornadas/')
      .then(setDatos)
      .catch(fallo => setError(fallo.message))

  }, [consultarAPI])

  async function actualizar() {

    setError('')

    try {
      setDatos(await consultarAPI('/api/jornadas/'))
    } catch (fallo) {
      setError(fallo.message)
    }
  }

  async function operar(accion, adicionales = {}) {

    setProcesando(true)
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
      setMonto('')
      setMensaje('Operación realizada correctamente.')

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      setProcesando(false)
    }
  }

  if (!datos) {
    return <p>{error || 'Cargando información...'}</p>
  }

  const general = datos.jornada_general
  const activa = general?.estado === 'ACTIVA'
  const jornada = datos.mi_jornada
  const caja = jornada?.caja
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
        <div className="aviso-producto">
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

          {!general && (

            <button
              className="boton-principal"
              onClick={() => operar('iniciar')}
              disabled={procesando}
            >
              Iniciar jornada general
            </button>

          )}

          <h2>Asignación de cajeros</h2>

          <div className="tabla-personal-contenedor">

            <table className="tabla-personal">

              <thead>
                <tr>
                  <th>Cajero</th>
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
                    selecciones[cajero.id] ?? ''

                  return (

                    <tr key={cajero.id}>

                      <td>{cajero.nombre}</td>

                      <td>
                        {j?.estado || 'Sin ingresar'}
                      </td>

                      <td>
                        {j?.caja?.estado || 'Sin abrir'}
                      </td>

                      <td>
                        {j?.punto_venta?.nombre || 'Sin asignar'}
                      </td>

                      <td>

                        <div className="personal-acciones">

                          <select
                            value={seleccionado}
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

                            {datos.puntos_venta.map(punto => (

                              <option
                                key={punto.id}
                                value={punto.id}
                              >
                                {punto.nombre}
                              </option>

                            ))}

                          </select>

                          <button
                            className="boton-principal"
                            disabled={
                              !seleccionado ||
                              !activa ||
                              procesando ||
                              j?.estado === 'CERRADA'
                            }
                            onClick={() =>
                              operar('asignar', {
                                usuario_id: cajero.id,
                                punto_id: Number(seleccionado),
                              })
                            }
                          >
                            Asignar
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

          <h2>Mi punto de venta</h2>

          <p>
            {jornada?.punto_venta?.nombre ||
              'Sin punto de venta asignado'}
          </p>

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

          {activa &&
            jornada?.estado === 'ACTIVA' &&
            (!caja || caja.estado === 'ABIERTA') && (

              <div className="form-producto">

                <h2>
                  {caja ? 'Cerrar caja' : 'Abrir caja'}
                </h2>

                <div className="producto-campos">

                  <label>

                    {caja
                      ? 'Efectivo contado (opcional)'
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
                      (!caja && (
                        !jornada.punto_venta ||
                        monto === ''
                      )) ||
                      Number(monto) > 2147483647
                    }
                    onClick={() => {

                      if (caja && !window.confirm(
                        '¿Deseas cerrar tu caja?'
                      )) {
                        return
                      }

                      operar(
                        caja ? 'cerrar' : 'abrir',
                        monto === ''
                          ? {}
                          : { monto: Number(monto) }
                      )

                    }}
                  >

                    {caja ? 'Cerrar caja' : 'Abrir caja'}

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
              No se permiten nuevas operaciones.

            </div>

          )}

        </>
      )}

    </section>
  )
}