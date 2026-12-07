import { useEffect, useState } from 'react'
import './Catalogo.css'

const formularioVacio = {
  nombre: '',
  descripcion: '',
  estado: true,
}

const formatoPrecio = precio =>
  new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
  }).format(precio)

export default function Atracciones({
  consultarAPI,
  csrfToken,
}) {

  const [atracciones, setAtracciones] = useState([])
  const [busqueda, setBusqueda] = useState('')
  const [filtroEstado, setFiltroEstado] = useState('')
  const [form, setForm] = useState(null)
  const [editando, setEditando] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [procesando, setProcesando] = useState(false)
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')

  useEffect(() => {

    consultarAPI('/api/atracciones/')
      .then(setAtracciones)
      .catch(fallo => setError(fallo.message))
      .finally(() => setCargando(false))

  }, [consultarAPI])

  function nuevaAtraccion() {
    setForm({ ...formularioVacio })
    setEditando(null)
    setError('')
    setMensaje('')
  }

  function editarAtraccion(atraccion) {

    setEditando(atraccion.id)

    setForm({
      nombre: atraccion.nombre,
      descripcion: atraccion.descripcion,
      estado: atraccion.estado,
    })

    setError('')
    setMensaje('')
  }

  function cambiar(campo, valor) {
    setForm(anterior => ({
      ...anterior,
      [campo]: valor,
    }))
  }

  function cancelar() {
    setForm(null)
    setEditando(null)
    setError('')
  }

  function actualizarLista(atraccion) {

    setAtracciones(anterior => {

      const existe = anterior.some(
        item => item.id === atraccion.id
      )

      const lista = existe
        ? anterior.map(item =>
            item.id === atraccion.id
              ? atraccion
              : item
          )
        : [...anterior, atraccion]

      return lista.sort((a, b) =>
        a.nombre.localeCompare(b.nombre, 'es')
      )
    })
  }

  async function guardar(evento) {

    evento.preventDefault()

    setProcesando(true)
    setError('')
    setMensaje('')

    try {

      const ruta = editando
        ? `/api/atracciones/${editando}/`
        : '/api/atracciones/'

      const resultado = await consultarAPI(ruta, {
        method: editando ? 'PATCH' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify(form),
      })

      actualizarLista(resultado)
      cancelar()

      setMensaje('Atracción guardada correctamente.')

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      setProcesando(false)
    }
  }

  async function cambiarEstado(atraccion) {

    setProcesando(true)
    setError('')
    setMensaje('')

    try {

      const resultado = await consultarAPI(
        `/api/atracciones/${atraccion.id}/`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
          },
          body: JSON.stringify({
            estado: !atraccion.estado,
          }),
        }
      )

      actualizarLista(resultado)

      setMensaje(
        resultado.estado
          ? 'Atracción habilitada.'
          : 'Atracción deshabilitada.'
      )

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      setProcesando(false)
    }
  }

  const filtradas = atracciones.filter(atraccion => {

    const coincideNombre = atraccion.nombre
      .toLowerCase()
      .includes(busqueda.toLowerCase().trim())

    const coincideEstado =
      filtroEstado === '' ||
      String(atraccion.estado) === filtroEstado

    return coincideNombre && coincideEstado
  })

  const activas = atracciones.filter(
    atraccion => atraccion.estado
  ).length

  if (cargando) {
    return <p>Cargando atracciones...</p>
  }

  return (

    <section className="gestion-productos">

      <div className="encabezado-productos">

        <div>
          <h1>Control de atracciones</h1>
          <p className="subtitulo">
            Administración de las atracciones del parque.
          </p>
        </div>

        <button
          className="boton-principal"
          onClick={nuevaAtraccion}
          disabled={procesando}
        >
          + Agregar atracción
        </button>

      </div>

      <div className="indicadores">

        <div className="indicador">
          <span>Atracciones registradas</span>
          <strong>{atracciones.length}</strong>
        </div>

        <div className="indicador">
          <span>Habilitadas</span>
          <strong>{activas}</strong>
        </div>

        <div className="indicador">
          <span>Deshabilitadas</span>
          <strong>
            {atracciones.length - activas}
          </strong>
        </div>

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

      {form && (

        <form className="form-producto" onSubmit={guardar}>

          <h2>
            {editando
              ? 'Editar atracción'
              : 'Nueva atracción'}
          </h2>

          <fieldset
            className="producto-campos"
            disabled={procesando}
          >

            <label className="campo-completo">
              Nombre
              <input
                required
                maxLength={100}
                value={form.nombre}
                onChange={e =>
                  cambiar('nombre', e.target.value)
                }
              />
            </label>

            <label className="campo-completo">
              Descripción
              <textarea
                required
                maxLength={255}
                rows={3}
                value={form.descripcion}
                onChange={e =>
                  cambiar('descripcion', e.target.value)
                }
              />
            </label>

            <label className="opcion-check">

              <input
                type="checkbox"
                checked={form.estado}
                onChange={e =>
                  cambiar('estado', e.target.checked)
                }
              />

              Atracción habilitada

            </label>

            <div className="acciones-form campo-completo">

              <button
                type="button"
                className="boton-secundario"
                onClick={cancelar}
              >
                Cancelar
              </button>

              <button
                type="submit"
                className="boton-principal"
              >
                {procesando
                  ? 'Guardando...'
                  : 'Guardar atracción'}
              </button>

            </div>

          </fieldset>

        </form>
      )}

      <div className="filtros">

        <input
          placeholder="Buscar atracción..."
          value={busqueda}
          onChange={e => setBusqueda(e.target.value)}
        />

        <select
          value={filtroEstado}
          onChange={e =>
            setFiltroEstado(e.target.value)
          }
        >
          <option value="">Todos los estados</option>
          <option value="true">Habilitadas</option>
          <option value="false">Deshabilitadas</option>
        </select>

        <button
          onClick={() => {
            setBusqueda('')
            setFiltroEstado('')
          }}
        >
          Limpiar
        </button>

      </div>

      <p className="subtitulo">
        {filtradas.length} atracciones encontradas
      </p>

      <div className="catalogo">

        {filtradas.map(atraccion => (

          <article
            className="producto"
            key={atraccion.id}
          >

            <div className="producto-contenido">

              <span className="categoria">
                {atraccion.estado
                  ? 'Habilitada'
                  : 'Deshabilitada'}
              </span>

              <h3>{atraccion.nombre}</h3>

              <p>{atraccion.descripcion}</p>

              <strong>Productos asociados</strong>

              {atraccion.productos.length === 0 && (
                <p>Sin productos asociados.</p>
              )}

              {atraccion.productos.map(producto => (

                <p key={producto.id}>

                  {producto.nombre}
                  {' — '}
                  {formatoPrecio(producto.precio)}
                  {!producto.estado && ' (Inactivo)'}

                </p>

              ))}

              <div className="acciones-producto">

                <button
                  className="boton-secundario"
                  disabled={procesando}
                  onClick={() =>
                    editarAtraccion(atraccion)
                  }
                >
                  Editar
                </button>

                <button
                  className={
                    atraccion.estado
                      ? 'boton-desactivar'
                      : 'boton-principal'
                  }
                  disabled={procesando}
                  onClick={() =>
                    cambiarEstado(atraccion)
                  }
                >
                  {atraccion.estado
                    ? 'Deshabilitar'
                    : 'Habilitar'}
                </button>

              </div>

            </div>

          </article>

        ))}

      </div>

      {filtradas.length === 0 && (
        <div className="sin-resultados">
          No se encontraron atracciones.
        </div>
      )}

    </section>
  )
}