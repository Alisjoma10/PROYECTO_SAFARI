import { useEffect, useState } from 'react'
import './Catalogo.css'
import './Personal.css'

const roles = {
  ADMINISTRADOR: 'Administrador',
  CAJERO: 'Cajero',
  MESERO: 'Garzón',
  COCINA: 'Cocina',
}

const formularioVacio = {
  nombre: '',
  identificacion: '',
  correo: '',
  contrasena: '',
  rol: '',
  estado: true,
}

export default function Personal({
  consultarAPI,
  csrfToken,
}) {

  const [trabajadores, setTrabajadores] = useState([])
  const [busqueda, setBusqueda] = useState('')
  const [filtroRol, setFiltroRol] = useState('')
  const [filtroEstado, setFiltroEstado] = useState('')

  const [form, setForm] = useState(null)
  const [editando, setEditando] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [procesando, setProcesando] = useState(false)

  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')

  useEffect(() => {

    consultarAPI('/api/personal/')
      .then(setTrabajadores)
      .catch(fallo => setError(fallo.message))
      .finally(() => setCargando(false))

  }, [consultarAPI])

  function nuevoTrabajador() {

    setForm({ ...formularioVacio })
    setEditando(null)
    setError('')
    setMensaje('')
  }

  function editarTrabajador(trabajador) {

    setEditando(trabajador)

    setForm({
      nombre: trabajador.nombre,
      identificacion: trabajador.identificacion,
      correo: trabajador.correo,
      contrasena: '',
      rol: trabajador.rol || '',
      estado: trabajador.estado,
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

  function actualizarLista(trabajador) {

    setTrabajadores(anterior => {

      const existe = anterior.some(
        item => item.id === trabajador.id
      )

      const lista = existe
        ? anterior.map(item =>
            item.id === trabajador.id
              ? trabajador
              : item
          )
        : [...anterior, trabajador]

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
        ? `/api/personal/${editando.id}/`
        : '/api/personal/'

      const resultado = await consultarAPI(ruta, {
        method: editando ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify(form),
      })

      actualizarLista(resultado)
      cancelar()
      setMensaje('Trabajador guardado correctamente.')

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      setProcesando(false)
    }
  }

  async function cambiarEstado(trabajador) {

    const accion = trabajador.estado
      ? 'deshabilitar'
      : 'habilitar'

    if (!window.confirm(
      `¿Deseas ${accion} a ${trabajador.nombre}?`
    )) {
      return
    }

    setProcesando(true)
    setError('')
    setMensaje('')

    try {

      const resultado = await consultarAPI(
        `/api/personal/${trabajador.id}/`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
          },
          body: JSON.stringify({
            estado: !trabajador.estado,
          }),
        }
      )

      actualizarLista(resultado)

      setMensaje(
        resultado.estado
          ? 'Trabajador habilitado.'
          : 'Trabajador deshabilitado.'
      )

    } catch (fallo) {

      setError(fallo.message)

    } finally {

      setProcesando(false)
    }
  }

  const filtrados = trabajadores.filter(trabajador => {

    const texto = busqueda.toLowerCase().trim()

    const coincideBusqueda = [
      trabajador.nombre,
      trabajador.identificacion,
      trabajador.correo,
    ].some(valor =>
      valor.toLowerCase().includes(texto)
    )

    const coincideRol =
      filtroRol === '' ||
      trabajador.rol === filtroRol

    const coincideEstado =
      filtroEstado === '' ||
      String(trabajador.estado) === filtroEstado

    return coincideBusqueda &&
      coincideRol &&
      coincideEstado
  })

  const activos = trabajadores.filter(
    trabajador => trabajador.estado
  ).length

  if (cargando) {
    return <p>Cargando trabajadores...</p>
  }

  return (

    <section className="gestion-productos">

      <div className="encabezado-productos">

        <div>
          <h1>Control de personal</h1>
          <p className="subtitulo">
            Administración de trabajadores y cuentas de acceso.
          </p>
        </div>

        <button
          className="boton-principal"
          onClick={nuevoTrabajador}
          disabled={procesando}
        >
          + Agregar trabajador
        </button>

      </div>

      <div className="indicadores">

        <div className="indicador">
          <span>Trabajadores registrados</span>
          <strong>{trabajadores.length}</strong>
        </div>

        <div className="indicador">
          <span>Activos</span>
          <strong>{activos}</strong>
        </div>

        <div className="indicador">
          <span>Inactivos</span>
          <strong>
            {trabajadores.length - activos}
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

        <form
          className="form-producto"
          onSubmit={guardar}
        >

          <h2>
            {editando
              ? 'Editar trabajador'
              : 'Nuevo trabajador'}
          </h2>

          <fieldset
            className="producto-campos"
            disabled={procesando}
          >

            <label>
              Nombre completo

              <input
                required
                maxLength={150}
                value={form.nombre}
                onChange={e =>
                  cambiar('nombre', e.target.value)
                }
              />
            </label>

            <label>
              RUT

              <input
                required
                maxLength={12}
                placeholder="12.345.678-9"
                value={form.identificacion}
                onChange={e => {

                  const valor = e.target.value

                  if (/^[0-9kK.-]*$/.test(valor)) {
                    cambiar('identificacion', valor)
                  }
                }}
              />
            </label>

            <label>
              Correo electrónico

              <input
                required
                type="email"
                maxLength={254}
                autoComplete="off"
                value={form.correo}
                onChange={e =>
                  cambiar('correo', e.target.value)
                }
              />
            </label>

            <label>
              Contraseña

              <input
                type="password"
                autoComplete="new-password"
                minLength={8}
                maxLength={128}
                required={!editando?.tiene_cuenta}
                placeholder={
                  editando?.tiene_cuenta
                    ? 'Vacío para conservar contraseña'
                    : 'Mínimo 8 caracteres'
                }
                value={form.contrasena}
                onChange={e =>
                  cambiar('contrasena', e.target.value)
                }
              />
            </label>

            <label>
              Rol del trabajador

              <select
                required
                value={form.rol}
                disabled={Boolean(editando?.rol)}
                onChange={e =>
                  cambiar('rol', e.target.value)
                }
              >

                <option value="">
                  Seleccionar rol
                </option>

                {Object.entries(roles).map(
                  ([codigo, nombre]) => (

                    <option
                      key={codigo}
                      value={codigo}
                    >
                      {nombre}
                    </option>

                  )
                )}

              </select>
            </label>

            <label className="opcion-check">

              <input
                type="checkbox"
                checked={form.estado}
                onChange={e =>
                  cambiar('estado', e.target.checked)
                }
              />

              Trabajador activo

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
                  : 'Guardar trabajador'}
              </button>

            </div>

          </fieldset>

        </form>

      )}

      <div className="filtros">

        <input
          placeholder="Buscar por nombre, RUT o correo..."
          value={busqueda}
          onChange={e =>
            setBusqueda(e.target.value)
          }
        />

        <select
          value={filtroRol}
          onChange={e =>
            setFiltroRol(e.target.value)
          }
        >

          <option value="">Todos los roles</option>

          {Object.entries(roles).map(
            ([codigo, nombre]) => (

              <option key={codigo} value={codigo}>
                {nombre}
              </option>

            )
          )}

        </select>

        <select
          value={filtroEstado}
          onChange={e =>
            setFiltroEstado(e.target.value)
          }
        >

          <option value="">Todos los estados</option>
          <option value="true">Activos</option>
          <option value="false">Inactivos</option>

        </select>

        <button onClick={() => {

          setBusqueda('')
          setFiltroRol('')
          setFiltroEstado('')

        }}>
          Limpiar
        </button>

      </div>

      <p className="subtitulo">
        {filtrados.length} trabajadores encontrados
      </p>

      <div className="tabla-personal-contenedor">

        <table className="tabla-personal">

          <thead>

            <tr>
              <th>Nombre</th>
              <th>RUT</th>
              <th>Correo</th>
              <th>Rol</th>
              <th>Estado</th>
              <th>Acciones</th>
            </tr>

          </thead>

          <tbody>

            {filtrados.map(trabajador => (

              <tr key={trabajador.id}>

                <td>
                  <strong>{trabajador.nombre}</strong>
                </td>

                <td>{trabajador.identificacion}</td>

                <td>{trabajador.correo || 'Sin cuenta'}</td>

                <td>
                  {roles[trabajador.rol] || 'Sin rol'}
                </td>

                <td>

                  <span className={
                    trabajador.estado
                      ? 'personal-activo'
                      : 'personal-inactivo'
                  }>
                    {trabajador.estado
                      ? 'Activo'
                      : 'Inactivo'}
                  </span>

                </td>

                <td>

                  <div className="personal-acciones">

                    <button
                      className="boton-secundario"
                      disabled={
                        procesando ||
                        trabajador.cuenta_protegida
                      }
                      onClick={() =>
                        editarTrabajador(trabajador)
                      }
                    >
                      Editar
                    </button>

                    <button
                      className={
                        trabajador.estado
                          ? 'boton-desactivar'
                          : 'boton-principal'
                      }
                      disabled={
                        procesando ||
                        trabajador.cuenta_protegida
                      }
                      onClick={() =>
                        cambiarEstado(trabajador)
                      }
                    >
                      {trabajador.estado
                        ? 'Deshabilitar'
                        : 'Habilitar'}
                    </button>

                  </div>

                </td>

              </tr>

            ))}

          </tbody>

        </table>

        {filtrados.length === 0 && (

          <div className="sin-resultados">
            No se encontraron trabajadores.
          </div>

        )}

      </div>

    </section>
  )
}