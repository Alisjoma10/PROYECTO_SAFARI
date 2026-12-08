import { useEffect, useState } from 'react'
import Catalogo from './components/Catalogo'
import Atracciones from './components/Atracciones'
import Personal from './components/Personal'
import Jornadas from './components/Jornadas'
import Ventas from './components/Ventas'
import Restaurante from './components/Restaurante'
import Configuracion from './components/Configuracion'
import { Reportes, Historial, Consumos } from './components/Reportes'
import './App.css'

const nombresRoles = {
  ADMINISTRADOR: 'Administrador', CAJERO: 'Cajero', MESERO: 'Garzón', COCINA: 'Cocina',
}

async function consultarAPI(ruta, opciones = {}) {
  const respuesta = await fetch(ruta, { credentials: 'same-origin', ...opciones })
  const datos = await respuesta.json().catch(() => ({}))
  if (!respuesta.ok) {
    throw new Error(datos.error || datos.detail || 'Error de comunicación con el servidor.')
  }
  return datos
}

function Login({ iniciarSesion, error, procesando, listo }) {
  const [correo, setCorreo] = useState('')
  const [contrasena, setContrasena] = useState('')
  const [mostrarClave, setMostrarClave] = useState(false)

  function enviar(evento) {
    evento.preventDefault()
    iniciarSesion(correo, contrasena)
  }

  return (
    <main className="pantalla-login">
      <div className="franja-superior">
        <div className="franja-imagen"></div>
        <img className="logo-franja" src="/safari/logo_safari.png" alt="Parque Safari" />
      </div>

      <section className="login-contenido">
        <div className="login-ilustracion">
          <img className="leon-login" src="/safari/leon.png" alt="León del Parque Safari" />
        </div>

        <form className="formulario-login" onSubmit={enviar}>
          <h1>Sistema POS</h1>
          <p>Parque Safari de Rancagua</p>

          <label htmlFor="correo">Usuario</label>
          <input
            id="correo"
            type="email"
            placeholder="Ingresa tu correo"
            value={correo}
            onChange={e => setCorreo(e.target.value)}
            required
          />

          <label htmlFor="contrasena">Contraseña</label>
          <input
            id="contrasena"
            type={mostrarClave ? 'text' : 'password'}
            placeholder="Ingresa tu contraseña"
            value={contrasena}
            onChange={e => setContrasena(e.target.value)}
            required
          />

          <label className="mostrar-clave">
            <input
              type="checkbox"
              checked={mostrarClave}
              onChange={e => setMostrarClave(e.target.checked)}
            />
            Mostrar contraseña
          </label>

          {error && <div role="alert" className="error">{error}</div>}

          <button type="submit" disabled={procesando || !listo}>
            {procesando ? 'Ingresando...' : 'Iniciar sesión'}
          </button>
        </form>
      </section>
    </main>
  )
}

function Panel({ usuario, cerrarSesion, error, csrfToken }) {
  const rol = usuario.rol
  const administrador = rol === 'ADMINISTRADOR'
  const cajero = rol === 'CAJERO'
  const operador = administrador || cajero
  const [seccion, setSeccion] = useState(administrador ? 'reportes' : cajero ? 'caja' : 'restaurante')
  const [menuAbierto, setMenuAbierto] = useState(false)
  const [punto, setPunto] = useState(null)
  const [ventaPendiente, setVentaPendiente] = useState(false)
  const [aviso, setAviso] = useState('')

  const props = { consultarAPI, csrfToken, rol }

  const opciones = administrador ? [
    ['reportes', 'Inicio / reportes'], ['productos', 'Control de productos'],
    ['atracciones', 'Control de atracciones'], ['configuracion', 'POS, menús y mesas'],
    ['personal', 'Control de personal'], ['jornadas', 'Jornadas y asignaciones'],
    ['historial', 'Historial de cajas'], ['caja', 'Mi caja'], ['ventas', 'Punto de venta'],
    ['restaurante', 'Restaurante'], ['consumos', 'Consumo interno'],
  ] : cajero
    ? [['caja', 'Mi caja / cambiar POS'], ['ventas', 'Punto de venta'], ...(punto?.tipo === 'RESTAURANTE' ? [['restaurante', 'Mesas y pedidos']] : []), ['historial', 'Historial de cajas'], ['consumos', 'Consumo interno']]
    : [['restaurante', rol === 'COCINA' ? 'Órdenes de preparación' : 'Mesas y pedidos']]

  function irA(id) {
    if (id !== seccion && ventaPendiente) {
      setAviso('Finaliza o cancela la venta actual antes de cambiar de sección o POS.')
      setMenuAbierto(false)
      return
    }
    setAviso('')
    setSeccion(id)
    setMenuAbierto(false)
  }

  return (
    <div className={`sistema ${menuAbierto ? 'menu-abierto' : ''}`}>
      <header className="cabecera">
        <div className="cabecera-izquierda">
          <button type="button" className="boton-menu" onClick={() => setMenuAbierto(!menuAbierto)} aria-label="Abrir menú principal" aria-expanded={menuAbierto}>
            ☰
          </button>
          <div className="marca-cabecera">
            <img src="/safari/logo_safari.png" alt="Parque Safari" />
            <div>
              <strong>SISTEMA POS</strong>
              <small>Parque Safari Chile</small>
            </div>
          </div>
        </div>

        <div className="usuario">
          <strong>{usuario.nombre}</strong>
          <small>{nombresRoles[rol]}</small>
        </div>
      </header>

      <aside className="menu-lateral">
        <div className="menu-fondo"></div>
        <div className="menu-marca">
          <div className="marca-agua-safari" aria-hidden="true"></div>
          <h2>PARQUE SAFARI</h2>
        </div>

        <span className="menu-titulo">MENÚ PRINCIPAL</span>

        <nav className="menu-opciones">
          {opciones.map(([id, nombre]) => (
            <button key={id} type="button" aria-current={seccion === id ? 'page' : undefined} className={seccion === id ? 'activo' : ''} onClick={() => irA(id)}>
              {nombre}
            </button>
          ))}
        </nav>

        <button type="button" className="cerrar-sesion" onClick={() => { if (ventaPendiente) { setAviso('Finaliza o cancela la venta antes de cerrar sesión.'); setMenuAbierto(false) } else cerrarSesion() }}>Cerrar sesión</button>
      </aside>

      {menuAbierto && <div className="capa-menu" onClick={() => setMenuAbierto(false)}></div>}

      <main className="contenido">
        {error && <div role="alert" className="error">{error}</div>}
        {aviso && <div role="alert" className="error">{aviso}</div>}
        {administrador && seccion === 'reportes' && <Reportes {...props} />}
        {administrador && seccion === 'productos' && <Catalogo {...props} />}
        {administrador && seccion === 'atracciones' && <Atracciones {...props} />}
        {administrador && seccion === 'personal' && <Personal {...props} />}
        {administrador && seccion === 'configuracion' && <Configuracion {...props} />}
        {administrador && seccion === 'jornadas' && <Jornadas key="admin" {...props} />}
        {operador && seccion === 'caja' && <Jornadas key="caja" {...props} rol="CAJERO" alCambiarPos={setPunto} />}
        {operador && seccion === 'ventas' && <Ventas {...props} alCambiarPos={setPunto} alCambiarPendiente={setVentaPendiente} irACaja={() => irA('caja')} />}
        {operador && seccion === 'historial' && <Historial {...props} />}
        {operador && seccion === 'consumos' && <Consumos {...props} />}
        {seccion === 'restaurante' && <Restaurante {...props} />}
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
    let vigente = true
    consultarAPI('/api/sesion/')
      .then(datos => {
        if (vigente) {
          setUsuario(datos.usuario)
          setCsrfToken(datos.csrfToken)
        }
      })
      .catch(fallo => {
        if (vigente) setError(fallo.message + ' Recarga la página para reintentar.')
      })
      .finally(() => {
        if (vigente) setCargando(false)
      })
    return () => { vigente = false }
  }, [])

  async function iniciarSesion(correo, contrasena) {
    setError('')
    setProcesando(true)
    try {
      const datos = await consultarAPI('/api/login/', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
        body: JSON.stringify({ correo, contrasena }),
      })
      setUsuario(datos.usuario)
      setCsrfToken(datos.csrfToken)
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setProcesando(false)
    }
  }

  async function cerrarSesion() {
    setError('')
    try {
      const datos = await consultarAPI('/api/logout/', { method: 'POST', headers: { 'X-CSRFToken': csrfToken } })
      setUsuario(null)
      setCsrfToken(datos.csrfToken)
    } catch (fallo) {
      setError(fallo.message)
    }
  }

  if (cargando) return <div className="cargando">Cargando sistema...</div>
  if (!usuario) return <Login iniciarSesion={iniciarSesion} error={error} procesando={procesando} listo={!!csrfToken} />
  return <Panel key={usuario.id} usuario={usuario} cerrarSesion={cerrarSesion} error={error} csrfToken={csrfToken} />
}
