import { useEffect, useState } from 'react'
import './Catalogo.css'

const formatoPrecio = (precio) => new Intl.NumberFormat('es-CL', {
  style: 'currency', currency: 'CLP',
}).format(precio)

const formularioVacio = () => ({
  nombre: '', descripcion: '', precio: '', imagen: '',
  categoria: '', menu_ids: [], estado: true, requiere_preparacion: false,
})

function FormularioProducto({ datos, producto, guardar, cancelar, ocupado, error }) {
  const [form, setForm] = useState(() => producto ? {
    nombre: producto.nombre,
    descripcion: producto.descripcion,
    precio: String(producto.precio),
    imagen: producto.imagen,
    categoria: String(producto.categoria_id),
    menu_ids: [...producto.menu_ids],
    estado: producto.estado,
    requiere_preparacion: producto.requiere_preparacion,
  } : formularioVacio())

  const [tipo, setTipo] = useState(producto?.tipo || 'RESTAURANTE')
  function cambiar(campo, valor) {
    setForm(anterior => ({ ...anterior, [campo]: valor }))
  }

  function cambiarMenu(id, marcado) {
    setForm(anterior => ({
      ...anterior,
      menu_ids: marcado
        ? [...anterior.menu_ids, id]
        : anterior.menu_ids.filter(item => item !== id),
    }))
  }

  function enviar(evento) {
    evento.preventDefault()
    guardar({
      ...form,
      nombre: form.nombre.trim(),
      descripcion: form.descripcion.trim(),
      imagen: form.imagen.trim(),
      precio: Number(form.precio),
      categoria: Number(form.categoria),
      atraccion: null,
    })
  }

  return (
    <section className="form-producto" aria-label="Formulario de producto">
      <h2>{producto ? 'Editar producto' : 'Agregar producto'}</h2>
      <form onSubmit={enviar}>
        <fieldset disabled={ocupado} className="producto-campos">
          <label>Nombre
            <input autoFocus required maxLength={150} value={form.nombre}
              onChange={e => cambiar('nombre', e.target.value)} />
          </label>
          <label>Precio (CLP)
  <input
    required
    type="text"
    inputMode="numeric"
    pattern="[0-9]+"
    maxLength={10}
    value={form.precio}
    onChange={e => {
      if (/^[0-9]*$/.test(e.target.value) && Number(e.target.value) <= 2147483647) {
        cambiar('precio', e.target.value)
      }
    }}
  />
</label>
          <label className="campo-completo">Descripción
            <textarea required maxLength={255} rows={3} value={form.descripcion}
              onChange={e => cambiar('descripcion', e.target.value)} />
          </label>
          <label>Tipo de POS<select value={tipo} onChange={e => {setTipo(e.target.value);setForm({...form,categoria:'',menu_ids:[],requiere_preparacion:false})}}><option value="RESTAURANTE">Restaurante</option><option value="TIENDA">Tienda</option></select></label>
          <label>Categoría
            <select required value={form.categoria} onChange={e => cambiar('categoria', e.target.value)}>
              <option value="">Seleccionar categoría</option>
              {datos.categorias.filter(c => c.tipo === tipo && (c.estado || String(c.id) === form.categoria)).map(c => <option key={c.id} value={c.id}>
                {c.nombre}{!c.estado ? ' (inactiva)' : ''}
              </option>)}
            </select>
          </label>
          {tipo === 'RESTAURANTE' && <label className="opcion-check"><input type="checkbox" checked={form.requiere_preparacion} onChange={e=>cambiar('requiere_preparacion',e.target.checked)}/> Requiere preparación en cocina</label>}
          <label className="campo-completo">URL de fotografía (opcional)
            <input type="text" maxLength={255} placeholder="https://..." value={form.imagen}
              onChange={e => cambiar('imagen', e.target.value)} />
          </label>
          <fieldset className="campo-completo selector-menus">
            <legend>Menús y puntos de venta</legend>
            {datos.menus.length === 0 && <p>No hay menús registrados.</p>}
            {datos.menus.filter(m => m.tipo === tipo).map(menu => (
              <label key={menu.id} className="opcion-check">
                <input type="checkbox" checked={form.menu_ids.includes(menu.id)}
                  onChange={e => cambiarMenu(menu.id, e.target.checked)} />
                {menu.punto_venta} — {menu.nombre}
                {(!menu.estado || !menu.punto_activo) && ' (inactivo)'}
              </label>
            ))}
            <small>Asigna los menús correspondientes. Un producto activo requiere al menos un menú activo.</small>
          </fieldset>
          <label className="opcion-check campo-completo">
            <input type="checkbox" checked={form.estado}
              onChange={e => cambiar('estado', e.target.checked)} /> Producto activo
          </label>
          {error && <div role="alert" className="error campo-completo">{error}</div>}
          <div className="acciones-form campo-completo">
            <button className="boton-secundario" type="button" onClick={cancelar}>Cancelar</button>
            <button className="boton-principal" type="submit">{ocupado ? 'Guardando...' : 'Guardar producto'}</button>
          </div>
        </fieldset>
      </form>
    </section>
  )
}

export default function Catalogo({ consultarAPI, csrfToken }) {
  const [datos, setDatos] = useState(null)
  const [busqueda, setBusqueda] = useState('')
  const [categoria, setCategoria] = useState('')
  const [puntoVenta, setPuntoVenta] = useState('')
  const [estado, setEstado] = useState('todos')
  const [edicion, setEdicion] = useState(null)
  const [ocupado, setOcupado] = useState(false)
  const [error, setError] = useState('')
  const [errorFormulario, setErrorFormulario] = useState('')
  const [aviso, setAviso] = useState('')

  useEffect(() => {
    let vigente = true
    consultarAPI('/api/productos/')
      .then(resultado => {
        if (vigente) setDatos({
          ...resultado,
          productos: resultado.productos.filter(p => p.tipo !== 'ATRACCIONES' && !p.atraccion_id),
          categorias: resultado.categorias.filter(c => c.tipo !== 'ATRACCIONES'),
          puntos_venta: resultado.puntos_venta.filter(p => p.tipo !== 'ATRACCIONES'),
          menus: resultado.menus.filter(m => m.tipo !== 'ATRACCIONES'),
        })
      })
      .catch(fallo => { if (vigente) setError(fallo.message) })
    return () => { vigente = false }
  }, [consultarAPI])

  async function modificar(id, cambios) {
    const ruta = id == null ? '/api/productos/' : `/api/productos/${id}/`
    const producto = await consultarAPI(ruta, {
      method: id == null ? 'POST' : 'PATCH',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
      body: JSON.stringify(cambios),
    })
    setDatos(anterior => ({
      ...anterior,
      productos: [...anterior.productos.filter(p => p.id !== producto.id), producto]
        .sort((a, b) => a.nombre.localeCompare(b.nombre, 'es')),
    }))
    return producto
  }

  function abrirFormulario(producto = null) {
    setErrorFormulario('')
    setError('')
    setAviso('')
    setEdicion({ producto })
  }

  async function guardar(cambios) {
    setOcupado(true)
    setErrorFormulario('')
    try {
      const producto = await modificar(edicion.producto?.id, cambios)
      setEdicion(null)
      setAviso(`Producto guardado: ${producto.nombre}`)
      limpiarFiltros()
    } catch (fallo) {
      setErrorFormulario(fallo.message)
    } finally {
      setOcupado(false)
    }
  }

  async function cambiarEstado(producto) {
    if (!window.confirm(`¿${producto.estado ? 'Desactivar' : 'Activar'} ${producto.nombre}?`)) return
    setError('')
    setAviso('')
    setOcupado(true)
    try {
      const resultado = await modificar(producto.id, { estado: !producto.estado })
      setAviso(`${resultado.nombre}: ${resultado.estado ? 'activo' : 'inactivo'}.`)
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setOcupado(false)
    }
  }

  async function eliminarProducto(producto) {
    if (!window.confirm(`¿Eliminar definitivamente "${producto.nombre}"? Si tiene ventas o pedidos, se retirará del catálogo conservando su historial.`)) return
    setError('')
    setAviso('')
    setOcupado(true)
    try {
      const resultado = await consultarAPI(`/api/productos/${producto.id}/`, {
        method: 'DELETE', headers: { 'X-CSRFToken': csrfToken },
      })
      setDatos(anterior => ({
        ...anterior,
        productos: anterior.productos.filter(p => p.id !== producto.id),
      }))
      setAviso(resultado.archivado ? `Producto eliminado del catálogo: ${producto.nombre}. Se conservó su historial.` : `Producto eliminado: ${producto.nombre}.`)
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setOcupado(false)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  }

  function limpiarFiltros() {
    setBusqueda('')
    setCategoria('')
    setPuntoVenta('')
    setEstado('todos')
  }

  if (!datos) return error ? <div className="error">{error}</div> : <p>Cargando productos...</p>

  const filtrados = datos.productos.filter(p =>
    p.nombre.toLowerCase().includes(busqueda.trim().toLowerCase()) &&
    (!categoria || String(p.categoria_id) === categoria) &&
    (!puntoVenta || p.puntos_venta.some(punto => String(punto.id) === puntoVenta)) &&
    (estado === 'todos' || p.estado === (estado === 'activos'))
  )

  return (
    <section className="gestion-productos">
      <div className="encabezado-productos">
        <div>
          <h1>Catálogo de productos</h1>
          <p className="subtitulo">Administración de productos de restaurante y tienda. Las entradas se gestionan en Control de atracciones.</p>
        </div>
        <button className="boton-principal" disabled={ocupado || !!edicion}
          onClick={() => abrirFormulario()}>+ Agregar producto</button>
      </div>
      <div className="indicadores">
        <div className="indicador"><span>Productos activos</span><strong>{datos.productos.filter(p => p.estado).length}</strong></div>
        <div className="indicador"><span>Categorías</span><strong>{datos.categorias.length}</strong></div>
        <div className="indicador"><span>Puntos de venta</span><strong>{datos.puntos_venta.length}</strong></div>
      </div>
      {aviso && <div role="status" className="aviso-producto">{aviso}</div>}
      {error && <div role="alert" className="error">{error}</div>}
      {edicion && <FormularioProducto key={edicion.producto?.id ?? 'nuevo'}
        datos={datos} producto={edicion.producto} guardar={guardar}
        cancelar={() => setEdicion(null)} ocupado={ocupado} error={errorFormulario} />}
      <h2>Productos registrados</h2>
      <div className="filtros filtros-productos">
        <input aria-label="Buscar producto" placeholder="Buscar producto..." value={busqueda} onChange={e => setBusqueda(e.target.value)} />
        <select aria-label="Categoría" value={categoria} onChange={e => setCategoria(e.target.value)}>
          <option value="">Todas las categorías</option>
          {datos.categorias.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
        </select>
        <select aria-label="Punto de venta" value={puntoVenta} onChange={e => setPuntoVenta(e.target.value)}>
          <option value="">Todos los puntos de venta</option>
          {datos.puntos_venta.map(p => <option key={p.id} value={p.id}>{p.nombre}</option>)}
        </select>
        <select aria-label="Estado" value={estado} onChange={e => setEstado(e.target.value)}>
          <option value="todos">Todos los estados</option><option value="activos">Activos</option><option value="inactivos">Inactivos</option>
        </select>
        <button onClick={limpiarFiltros}>Limpiar</button>
      </div>
      <p className="subtitulo">{filtrados.length} de {datos.productos.length} productos</p>
      <div className="catalogo">
        {filtrados.map(producto => (
          <article key={producto.id} className={`producto ${producto.estado ? '' : 'producto-inactivo'}`}>
            {producto.imagen && <img src={producto.imagen} alt={producto.nombre} loading="lazy" onError={e => { e.currentTarget.style.display = 'none' }} />}
            <div className="producto-contenido">
              <span className="categoria">{producto.categoria}</span>
              <h3>{producto.nombre}</h3><p>{producto.descripcion}</p>
              <small>{producto.puntos_venta.map(p => p.nombre).join(' · ') || 'Sin POS asignado'}</small>
              <div className="producto-precio">
                <strong>{formatoPrecio(producto.precio)}</strong>
                <span className={producto.estado ? '' : 'etiqueta-inactiva'}>{producto.estado ? 'Activo' : 'Inactivo'}</span>
              </div>
              <div className="acciones-producto">
                <button className="boton-secundario" disabled={ocupado || !!edicion}
                  onClick={() => { abrirFormulario(producto); window.scrollTo({ top: 0, behavior: 'smooth' }) }}>Editar</button>
                <button className={producto.estado ? 'boton-desactivar' : 'boton-principal'} disabled={ocupado || !!edicion}
                  onClick={() => cambiarEstado(producto)}>{producto.estado ? 'Desactivar' : 'Activar'}</button>
                <button type="button" className="boton-eliminar" disabled={ocupado || !!edicion}
                  onClick={() => eliminarProducto(producto)}>Eliminar</button>
              </div>
            </div>
          </article>
        ))}
      </div>
      {!filtrados.length && <div className="sin-resultados">No se encontraron productos.</div>}
    </section>
  )
}
