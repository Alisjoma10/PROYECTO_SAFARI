import { useEffect, useState } from 'react'
import './App.css'

const formatoPrecio = (precio) =>
  new Intl.NumberFormat('es-CL', {
    style: 'currency',
    currency: 'CLP',
  }).format(precio)

const nombresRoles = {
  ADMINISTRADOR: 'Administrador',
  CAJERO: 'Cajero',
  MESERO: 'Garzón',
  COCINA: 'Cocina',
}

async function consultarAPI(ruta, opciones = {}) {
  const respuesta = await fetch(ruta, {
    credentials: 'same-origin',
    ...opciones,
  })

  const datos = await respuesta.json().catch(() => ({}))

  if (!respuesta.ok) {
    throw new Error(
      datos.error || datos.detail || 'Error de comunicación con el servidor.'
    )
  }

  return datos
}

function Login({ iniciarSesion, error, procesando }) {
  const [correo, setCorreo] = useState('')
  const [contrasena, setContrasena] = useState('')
  const [mostrarClave, setMostrarClave] = useState(false)

  function enviar(evento) {
    evento.preventDefault()
    iniciarSesion(correo, contrasena)
  }

  return (
    <main className="pantalla-login">

      <header className="cabecera-login">
        PARQUE SAFARI CHILE
      </header>

      <form className="formulario-login" onSubmit={enviar}>

        <h1>Sistema POS</h1>
        <p>Parque Safari de Rancagua</p>

        <label htmlFor="correo">Usuario</label>

        <input
          id="correo"
          type="email"
          placeholder="Ingresa tu correo"
          value={correo}
          onChange={(e) => setCorreo(e.target.value)}
          required
        />

        <label htmlFor="contrasena">Contraseña</label>

        <input
          id="contrasena"
          type={mostrarClave ? 'text' : 'password'}
          placeholder="Ingresa tu contraseña"
          value={contrasena}
          onChange={(e) => setContrasena(e.target.value)}
          required
        />

        <label className="mostrar-clave">
          <input
            type="checkbox"
            checked={mostrarClave}
            onChange={(e) => setMostrarClave(e.target.checked)}
          />
          Mostrar contraseña
        </label>

        {error && <div className="error">{error}</div>}

        <button type="submit" disabled={procesando}>
          {procesando ? 'Ingresando...' : 'Iniciar sesión'}
        </button>

      </form>
    </main>
  )
}

function Catalogo() {

  const [productos, setProductos] = useState([])
  const [categorias, setCategorias] = useState([])
  const [puntosVenta, setPuntosVenta] = useState([])

  const [busqueda, setBusqueda] = useState('')
  const [categoria, setCategoria] = useState('')
  const [puntoVenta, setPuntoVenta] = useState('')

  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {

    consultarAPI('/api/productos/')
      .then((datos) => {
        setProductos(datos.productos)
        setCategorias(datos.categorias)
        setPuntosVenta(datos.puntos_venta)
      })
      .catch((error) => setError(error.message))
      .finally(() => setCargando(false))

  }, [])

  const productosFiltrados = productos.filter((producto) => {

    const coincideNombre = producto.nombre
      .toLowerCase()
      .includes(busqueda.toLowerCase().trim())

    const coincideCategoria =
      categoria === '' ||
      String(producto.categoria_id) === categoria

    const coincidePunto =
      puntoVenta === '' ||
      producto.puntos_venta.some(
        (punto) => String(punto.id) === puntoVenta
      )

    return coincideNombre &&
      coincideCategoria &&
      coincidePunto
  })

  function limpiarFiltros() {
    setBusqueda('')
    setCategoria('')
    setPuntoVenta('')
  }

  if (cargando) return <p>Cargando productos...</p>

  if (error) return <div className="error">{error}</div>

  return (
    <section>

      <h1>Catálogo de productos</h1>

      <p className="subtitulo">
        Administración de productos del Parque Safari.
      </p>

      <div className="indicadores">

        <div className="indicador">
          <span>Productos disponibles</span>
          <strong>{productos.length}</strong>
        </div>

        <div className="indicador">
          <span>Categorías</span>
          <strong>{categorias.length}</strong>
        </div>

        <div className="indicador">
          <span>Puntos de venta</span>
          <strong>{puntosVenta.length}</strong>
        </div>

      </div>

      <h2>Productos registrados</h2>

      <div className="filtros">

        <input
          placeholder="Buscar producto..."
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
        />

        <select
          value={categoria}
          onChange={(e) => setCategoria(e.target.value)}
        >
          <option value="">Todas las categorías</option>

          {categorias.map((item) => (
            <option key={item.id} value={item.id}>
              {item.nombre}
            </option>
          ))}
        </select>

        <select
          value={puntoVenta}
          onChange={(e) => setPuntoVenta(e.target.value)}
        >
          <option value="">Todos los puntos de venta</option>

          {puntosVenta.map((item) => (
            <option key={item.id} value={item.id}>
              {item.nombre}
            </option>
          ))}
        </select>

        <button onClick={limpiarFiltros}>
          Limpiar
        </button>

      </div>

      <p className="subtitulo">
        {productosFiltrados.length} productos encontrados
      </p>

      <div className="catalogo">

        {productosFiltrados.map((producto) => (

          <article className="producto" key={producto.id}>

            {producto.imagen && (
              <img
                src={producto.imagen}
                alt={producto.nombre}
                loading="lazy"
              />
            )}

            <div className="producto-contenido">

              <span className="categoria">
                {producto.categoria}
              </span>

              <h3>{producto.nombre}</h3>

              <p>{producto.descripcion}</p>

              <small>
                {producto.puntos_venta
                  .map((punto) => punto.nombre)
                  .join(' · ')}
              </small>

              <div className="producto-precio">
                <strong>
                  {formatoPrecio(producto.precio)}
                </strong>
                <span>Disponible</span>
              </div>

            </div>

          </article>

        ))}

      </div>

      {productosFiltrados.length === 0 && (
        <div className="sin-resultados">
          No se encontraron productos.
        </div>
      )}

    </section>
  )
}

function Panel({ usuario, cerrarSesion, error }) {

  const [seccion, setSeccion] = useState('inicio')

  return (
    <div className="sistema">

      <header className="cabecera">

        <strong>SISTEMA POS — PARQUE SAFARI</strong>

        <div className="usuario">
          <strong>{usuario.nombre}</strong>
          <small>{nombresRoles[usuario.rol]}</small>
        </div>

      </header>

      <aside className="menu-lateral">

        <h2>PARQUE SAFARI</h2>

        <span className="menu-titulo">MENÚ PRINCIPAL</span>

        <button
          className={seccion === 'inicio' ? 'activo' : ''}
          onClick={() => setSeccion('inicio')}
        >
          Inicio
        </button>

        {usuario.rol === 'ADMINISTRADOR' && (
          <button
            className={seccion === 'productos' ? 'activo' : ''}
            onClick={() => setSeccion('productos')}
          >
            Control de productos
          </button>
        )}

        <button
          className="cerrar-sesion"
          onClick={cerrarSesion}
        >
          Cerrar sesión
        </button>

      </aside>

      <main className="contenido">

        {error && <div className="error">{error}</div>}

        {seccion === 'inicio' && (
          <>
            <h1>Bienvenido, {usuario.nombre}</h1>
            <p>Panel de {nombresRoles[usuario.rol]}</p>
          </>
        )}

        {seccion === 'productos' &&
          usuario.rol === 'ADMINISTRADOR' && (
            <Catalogo />
          )}

      </main>

    </div>
  )
}

export default function App() {

  const [usuario, setUsuario] = useState(null)
  const [csrfToken, setCsrfToken] = useState('')
  const [cargando, setCargando] = useState(true)
  const [procesando, setProcesando] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {

    consultarAPI('/api/sesion/')
      .then((datos) => {
        setUsuario(datos.usuario)
        setCsrfToken(datos.csrfToken)
      })
      .catch((error) => setError(error.message))
      .finally(() => setCargando(false))

  }, [])

  async function iniciarSesion(correo, contrasena) {

    setError('')
    setProcesando(true)

    try {

      const datos = await consultarAPI('/api/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({
          correo,
          contrasena,
        }),
      })

      setUsuario(datos.usuario)
      setCsrfToken(datos.csrfToken)

    } catch (error) {
      setError(error.message)

    } finally {
      setProcesando(false)
    }
  }

  async function cerrarSesion() {

    setError('')

    try {

      const datos = await consultarAPI('/api/logout/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrfToken,
        },
      })

      setUsuario(null)
      setCsrfToken(datos.csrfToken)

    } catch (error) {
      setError(error.message)
    }
  }

  if (cargando) {
    return <div className="cargando">Cargando sistema...</div>
  }

  if (!usuario) {
    return (
      <Login
        iniciarSesion={iniciarSesion}
        error={error}
        procesando={procesando}
      />
    )
  }

  return (
    <Panel
      key={usuario.id}
      usuario={usuario}
      cerrarSesion={cerrarSesion}
      error={error}
    />
  )
}