import { useEffect, useState } from 'react'
import './Catalogo.css'
import {Numero, enviar} from './Comun'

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
  const [entrada, setEntrada] = useState(null)
  const [menusEntrada, setMenusEntrada] = useState([])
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
    setEntrada(null)
    setForm({ ...formularioVacio })
    setEditando(null)
    setError('')
    setMensaje('')
  }

  function editarAtraccion(atraccion) {
    setEntrada(null)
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

  async function abrirEntrada(atraccion, producto = null) {
    try {
      const catalogo = await consultarAPI('/api/productos/')
      setMenusEntrada(catalogo.menus.filter(m => m.tipo === 'ATRACCIONES' && m.estado && m.punto_activo))
      const base = [...atraccion.productos].sort((a,b) => a.id-b.id)[0]
      const general = !base || producto?.id === base.id
      setForm(null); setEditando(null)
      setEntrada({atraccion: atraccion.id, nombreAtraccion: atraccion.nombre, general, id: producto?.id,
        nombre: producto?.nombre || (general ? atraccion.nombre : ''),
        descripcion: producto?.descripcion || '', precio: producto ? String(producto.precio) : '',
        imagen: producto ? (producto.imagen || '') : (base?.imagen || ''),
        menu_ids: producto?.menu_ids || base?.menu_ids || [], estado: producto?.estado ?? true})
      setError(''); setMensaje('')
    } catch (fallo) {setError(fallo.message)}
  }
  async function guardarEntrada(e) {
    e.preventDefault()
    setProcesando(true);setError('');setMensaje('')
    try {
      const ruta = `/api/atracciones/${entrada.atraccion}/entradas/${entrada.id ? entrada.id+'/' : ''}`
      const datos = {nombre:entrada.nombre, descripcion:entrada.descripcion, precio:Number(entrada.precio), imagen:entrada.imagen, menu_ids:entrada.menu_ids, estado:entrada.estado}
      actualizarLista(await enviar(consultarAPI, csrfToken, ruta, datos, entrada.id ? 'PATCH' : 'POST'))
      setEntrada(null);setMensaje('Entrada guardada correctamente.')
    } catch (fallo) {setError(fallo.message)} finally {setProcesando(false)}
  }

  async function eliminarAtraccion(atraccion) {
    if (!window.confirm(`¿Eliminar definitivamente "${atraccion.nombre}" y sus ${atraccion.productos.length} entradas asociadas? Las ventas y los tickets anteriores se conservarán.`)) return
    setProcesando(true); setError(''); setMensaje('')
    try {
      const resultado = await consultarAPI(`/api/atracciones/${atraccion.id}/`, {
        method: 'DELETE', headers: {'X-CSRFToken': csrfToken},
      })
      setAtracciones(anterior => anterior.filter(item => item.id !== atraccion.id))
      setMensaje(resultado.mensaje)
    } catch (fallo) { setError(fallo.message) }
    finally { setProcesando(false); window.scrollTo({top: 0, behavior: 'smooth'}) }
  }

  async function eliminarEntrada(atraccion, producto) {
    if (!window.confirm(`¿Eliminar definitivamente la entrada "${producto.nombre}"? Se conservará el historial de los tickets vendidos.`)) return
    setProcesando(true); setError(''); setMensaje('')
    try {
      const resultado = await consultarAPI(`/api/atracciones/${atraccion.id}/entradas/${producto.id}/`, {
        method: 'DELETE', headers: {'X-CSRFToken': csrfToken},
      })
      actualizarLista(resultado)
      setMensaje(resultado.archivado ? 'Entrada eliminada del catálogo. Se conservó el historial.' : 'Entrada eliminada correctamente.')
    } catch (fallo) { setError(fallo.message) }
    finally { setProcesando(false); window.scrollTo({top: 0, behavior: 'smooth'}) }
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

      {entrada && <form className="form-producto" onSubmit={guardarEntrada}><h2>{entrada.id?'Editar':'Nueva'} entrada {entrada.general?'general':'diferenciada'} · {entrada.nombreAtraccion}</h2><fieldset disabled={procesando} className="producto-campos">
        <label>Nombre<input required maxLength={150} value={entrada.nombre} onChange={e=>setEntrada({...entrada,nombre:e.target.value})}/></label>
        <label>Precio CLP<Numero value={entrada.precio} onChange={v=>setEntrada({...entrada,precio:v})}/></label>
        <label>{entrada.general?'Descripción':'Condición o requisito de la tarifa'}<input required maxLength={255} placeholder={entrada.general?'Describe la entrada':'Ej. Menores de 12 años'} value={entrada.descripcion} onChange={e=>setEntrada({...entrada,descripcion:e.target.value})}/>{!entrada.general && <small>El cajero verá este requisito y deberá confirmarlo antes de agregar la entrada.</small>}</label>
        <label>Imagen (opcional)<input type="text" maxLength={255} value={entrada.imagen} onChange={e=>setEntrada({...entrada,imagen:e.target.value})}/>{!entrada.general && <small>En el POS se comparte la fotografía de la atracción.</small>}</label>
        <label>Menú de atracciones<select required value={entrada.menu_ids[0] || ''} onChange={e=>setEntrada({...entrada,menu_ids:e.target.value?[Number(e.target.value)]:[]})}><option value="">Seleccionar</option>{menusEntrada.map(m=><option key={m.id} value={m.id}>{m.punto_venta} — {m.nombre}</option>)}</select></label>
        <label className="opcion-check"><input type="checkbox" checked={entrada.estado} onChange={e=>setEntrada({...entrada,estado:e.target.checked})}/> Entrada activa</label>
        <button type="button" className="boton-secundario" onClick={()=>setEntrada(null)}>Cancelar</button><button className="boton-principal" disabled={!entrada.menu_ids.length}>Guardar entrada</button>
      </fieldset></form>}
      {form && (

        <form className="form-producto" onSubmit={guardar}>

          <h2>
            {editando
              ? 'Editar atracción'
              : 'Nueva atracción'}
          </h2>
          {!editando && <p className="subtitulo">Después de guardar, agrega la entrada general con su precio. Las tarifas adicionales tendrán su propio requisito de venta.</p>}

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

              <strong>Entradas asociadas</strong>
              <button className="boton-secundario" disabled={procesando || !atraccion.estado} onClick={()=>abrirEntrada(atraccion)}>{atraccion.productos.length ? '+ Agregar tarifa diferenciada' : '+ Agregar entrada general'}</button>

              {atraccion.productos.length === 0 && (
                <p>Sin productos asociados.</p>
              )}

              {[...atraccion.productos].sort((a,b)=>a.id-b.id).map((producto, indice) => (

                <div className="entrada-asociada" key={producto.id}>
                  <p>

                  {producto.nombre}
                  {indice === 0 ? ' (General)' : ' (Diferenciada)'}
                  {' — '}
                  {formatoPrecio(producto.precio)}
                  {!producto.estado && ' (Inactivo)'}
                  </p>
                  <div className="acciones-entrada">
                    <button className="boton-secundario" disabled={procesando || !!form || !!entrada} onClick={()=>abrirEntrada(atraccion,producto)}>Editar entrada</button>
                    <button type="button" className="boton-eliminar" disabled={procesando || !!form || !!entrada}
                      onClick={()=>eliminarEntrada(atraccion,producto)}>Eliminar entrada</button>
                  </div>
                </div>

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
                <button type="button" className="boton-eliminar"
                  disabled={procesando || !!form || !!entrada}
                  onClick={() => eliminarAtraccion(atraccion)}>Eliminar atracción</button>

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