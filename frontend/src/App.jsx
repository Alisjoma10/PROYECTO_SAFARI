import { useEffect, useState } from 'react'
import Catalogo from './components/Catalogo'
import Atracciones from './components/Atracciones'
import './App.css'
import Jornadas from './components/Jornadas'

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
      <header className="cabecera-login">PARQUE SAFARI CHILE</header>
      <form className="formulario-login" onSubmit={enviar}>
        <h1>Sistema POS</h1><p>Parque Safari de Rancagua</p>
        <label htmlFor="correo">Usuario</label>
        <input id="correo" type="email" placeholder="Ingresa tu correo" value={correo}
          onChange={e => setCorreo(e.target.value)} required />
        <label htmlFor="contrasena">Contraseña</label>
        <input id="contrasena" type={mostrarClave ? 'text' : 'password'} placeholder="Ingresa tu contraseña"
          value={contrasena} onChange={e => setContrasena(e.target.value)} required />
        <label className="mostrar-clave"><input type="checkbox" checked={mostrarClave}
          onChange={e => setMostrarClave(e.target.checked)} /> Mostrar contraseña</label>
        {error && <div role="alert" className="error">{error}</div>}
        <button type="submit" disabled={procesando || !listo}>{procesando ? 'Ingresando...' : 'Iniciar sesión'}</button>
      </form>
    </main>
  )
}

function Panel({ usuario, cerrarSesion, error, csrfToken }) {
  const [seccion, setSeccion] = useState('inicio')
  return (
    <div className="sistema">
      <header className="cabecera">
        <strong>SISTEMA POS — PARQUE SAFARI</strong>
        <div className="usuario"><strong>{usuario.nombre}</strong><small>{nombresRoles[usuario.rol]}</small></div>
      </header>
      <aside className="menu-lateral">

        <h2>PARQUE SAFARI</h2>

        <span className="menu-titulo">
          MENÚ PRINCIPAL
        </span>

        <button
          className={seccion === 'inicio' ? 'activo' : ''}
          onClick={() => setSeccion('inicio')}
        >
          Inicio
        </button>

        {usuario.rol === 'ADMINISTRADOR' && (
          <>

            <button
              className={seccion === 'productos' ? 'activo' : ''}
              onClick={() => setSeccion('productos')}
            >
              Control de productos
            </button>

            <button
              className={seccion === 'atracciones' ? 'activo' : ''}
              onClick={() => setSeccion('atracciones')}
            >
              Control de atracciones
            </button>

            <button
              className={seccion === 'personal' ? 'activo' : ''}
              onClick={() => setSeccion('personal')}
            >
              Control de personal
            </button>

          </>
        )}

      {['ADMINISTRADOR', 'CAJERO'].includes(usuario.rol) && (
        <button
          className={seccion === 'jornadas' ? 'activo' : ''}
          onClick={() => setSeccion('jornadas')}
        >
          {usuario.rol === 'ADMINISTRADOR'
            ? 'Jornadas y asignaciones'
            : 'Mi caja'}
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

        {error && (
          <div role="alert" className="error">
            {error}
          </div>
        )}

        {seccion === 'inicio' && (
          <>
            <h1>Bienvenido, {usuario.nombre}</h1>
            <p>Panel de {nombresRoles[usuario.rol]}</p>
          </>
        )}

        {seccion === 'productos' &&
          usuario.rol === 'ADMINISTRADOR' && (
            <Catalogo
              consultarAPI={consultarAPI}
              csrfToken={csrfToken}
            />
        )}

        {seccion === 'atracciones' &&
          usuario.rol === 'ADMINISTRADOR' && (
            <Atracciones
              consultarAPI={consultarAPI}
              csrfToken={csrfToken}
            />
        )}

        {seccion === 'personal' &&
          usuario.rol === 'ADMINISTRADOR' && (
            <Personal
              consultarAPI={consultarAPI}
              csrfToken={csrfToken}
            />
        )}
        {seccion === 'jornadas' &&
  ['ADMINISTRADOR', 'CAJERO'].includes(usuario.rol) && (

    <Jornadas
      consultarAPI={consultarAPI}
      csrfToken={csrfToken}
      rol={usuario.rol}
    />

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
    let vigente = true
    consultarAPI('/api/sesion/')
      .then(datos => {
        if (vigente) { setUsuario(datos.usuario); setCsrfToken(datos.csrfToken) }
      })
      .catch(fallo => { if (vigente) setError(fallo.message + ' Recarga la página para reintentar.') })
      .finally(() => { if (vigente) setCargando(false) })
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
    } catch (fallo) { setError(fallo.message) }
    finally { setProcesando(false) }
  }

  async function cerrarSesion() {
    setError('')
    try {
      const datos = await consultarAPI('/api/logout/', { method: 'POST', headers: { 'X-CSRFToken': csrfToken } })
      setUsuario(null)
      setCsrfToken(datos.csrfToken)
    } catch (fallo) { setError(fallo.message) }
  }

  if (cargando) return <div className="cargando">Cargando sistema...</div>
  if (!usuario) return <Login iniciarSesion={iniciarSesion} error={error} procesando={procesando} listo={!!csrfToken} />
  return <Panel key={usuario.id} usuario={usuario} cerrarSesion={cerrarSesion} error={error} csrfToken={csrfToken} />
}
