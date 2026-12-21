import {useEffect, useState} from 'react'
import {Numero, enviar, Mensajes} from './Comun'
import './Operaciones.css'

const tipos = ['RESTAURANTE', 'ATRACCIONES', 'TIENDA']
const nombres = {pos:'Puntos de venta', menus:'Menús', categorias:'Categorías', mesas:'Mesas'}

export default function Configuracion({consultarAPI, csrfToken}) {
  const [grupo, setGrupo] = useState('pos')
  const [lista, setLista] = useState([])
  const [puntos, setPuntos] = useState([])
  const [form, setForm] = useState(null)
  const [ocupado, setOcupado] = useState(false)
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState('')
  const ruta = grupo === 'mesas' ? '/api/mesas/' : `/api/configuracion/${grupo}/`
  async function cargar() {
    try {
      const [registros, pos] = await Promise.all([consultarAPI(ruta), consultarAPI('/api/configuracion/pos/')])
      setLista(registros); setPuntos(pos)
    } catch (fallo) {setError(fallo.message)}
  }
  useEffect(() => {setForm(null);setError('');setMensaje('');setLista([]);cargar()}, [grupo])
  function cambiar(campo, valor) {setForm({...form,[campo]:valor})}
  async function guardar(e) {
    e.preventDefault(); setOcupado(true); setError('');setMensaje('')
    try {
      const datos = grupo === 'mesas' ? {identificador:form.identificador, capacidad:Number(form.capacidad), punto_venta:Number(form.punto_venta)} : grupo === 'pos' ? {nombre:form.nombre,tipo:form.tipo,estado:form.estado} : grupo === 'categorias' ? {nombre:form.nombre,descripcion:form.descripcion,tipo:form.tipo,estado:form.estado} : {nombre:form.nombre,descripcion:form.descripcion,punto_venta:Number(form.punto_venta),estado:form.estado}
      await enviar(consultarAPI,csrfToken,form.id ? `${ruta}${form.id}/` : ruta,datos,form.id?'PATCH':'POST')
      setForm(null);setMensaje('Registro guardado.');await cargar()
    } catch(fallo){setError(fallo.message)} finally{setOcupado(false)}
  }
  async function estado(item) {
    setOcupado(true);setError('');setMensaje('')
    try {await enviar(consultarAPI,csrfToken,`${ruta}${item.id}/`,{estado:grupo==='mesas'?(item.estado==='INACTIVA'?'DISPONIBLE':'INACTIVA'):!item.estado},'PATCH');await cargar();setMensaje('Estado actualizado.')} catch(fallo){setError(fallo.message)} finally{setOcupado(false)}
  }
  return <section className="gestion-productos"><h1>POS, menús, categorías y mesas</h1><p>Configuración operativa del parque.</p><div className="acciones-form pestanas">{Object.entries(nombres).map(([id,nombre])=><button key={id} disabled={ocupado} className={grupo===id?'boton-principal':'boton-secundario'} onClick={()=>setGrupo(id)}>{nombre}</button>)}</div><Mensajes error={error} mensaje={mensaje}/><div className="encabezado-productos"><h2>{nombres[grupo]}</h2><button className="boton-principal" disabled={ocupado} onClick={()=>setForm({nombre:'',descripcion:'',tipo:'RESTAURANTE',estado:true,identificador:'',capacidad:'',punto_venta:''})}>+ Agregar</button></div>
    {form && <form className="form-producto" onSubmit={guardar}><fieldset disabled={ocupado} className="producto-campos"><label>{grupo==='mesas'?'Código de mesa':'Nombre'}<input required maxLength={grupo==='mesas'?30:100} value={grupo==='mesas'?form.identificador:form.nombre} onChange={e=>cambiar(grupo==='mesas'?'identificador':'nombre',e.target.value)}/></label>
      {['pos','categorias'].includes(grupo)&&<label>Tipo de operación<select value={form.tipo} disabled={grupo==='pos'&&!!form.id} onChange={e=>cambiar('tipo',e.target.value)}>{tipos.map(t=><option key={t}>{t}</option>)}</select></label>}
      {['menus','categorias'].includes(grupo)&&<label>Descripción<input required maxLength={255} value={form.descripcion} onChange={e=>cambiar('descripcion',e.target.value)}/></label>}
      {['menus','mesas'].includes(grupo)&&<label>Punto de venta<select required value={form.punto_venta} onChange={e=>cambiar('punto_venta',e.target.value)}><option value="">Seleccionar</option>{puntos.filter(p=>grupo!=='mesas'||p.tipo==='RESTAURANTE').map(p=><option key={p.id} value={p.id}>{p.nombre}</option>)}</select></label>}
      {grupo==='mesas'&&<label>Capacidad<Numero min={1} max={100} value={String(form.capacidad)} onChange={v=>cambiar('capacidad',v)}/></label>}
      <div className="acciones-form campo-completo"><button type="button" className="boton-secundario" onClick={()=>setForm(null)}>Cancelar</button><button className="boton-principal">Guardar</button></div></fieldset></form>}
    <div className="tabla-personal-contenedor"><table className="tabla-personal"><thead><tr><th>Nombre / código</th><th>Tipo / POS</th><th>Estado</th><th>Acciones</th></tr></thead><tbody>{lista.map(item=><tr key={item.id}><td>{item.nombre||item.identificador}{item.capacidad&&` (${item.capacidad} personas)`}</td><td>{item.tipo||item.pos||puntos.find(p=>p.id===item.punto_venta)?.nombre}</td><td>{typeof item.estado==='boolean'?(item.estado?'Activo':'Inactivo'):item.estado}</td><td><div className="personal-acciones"><button className="boton-secundario" disabled={ocupado||item.estado==='OCUPADA'} onClick={()=>setForm({...item})}>Editar</button><button className="boton-secundario" disabled={ocupado||item.estado==='OCUPADA'} onClick={()=>estado(item)}>{item.estado===false||item.estado==='INACTIVA'?'Habilitar':'Deshabilitar'}</button></div></td></tr>)}</tbody></table></div>{!lista.length&&<p>No hay registros.</p>}
  </section>
}
