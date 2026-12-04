import { useCallback, useEffect, useState } from 'react'
import { ProveedorAvisos } from './components/ui.jsx'
import SesionDesarrollo from './components/SesionDesarrollo.jsx'
import CasosAsignados from './pages/CasosAsignados.jsx'
import DetalleCaso from './pages/DetalleCaso.jsx'

// Rutas internas del módulo con hash para no chocar con el ruteo del
// cascarón común: #/casos y #/casos/:id
function leerRuta() {
  const coincide = window.location.hash.match(/^#\/casos\/(\d+)/)
  return coincide ? { vista: 'caso', idCaso: Number(coincide[1]) } : { vista: 'casos' }
}

export default function App() {
  const [ruta, setRuta] = useState(leerRuta)
  const [version, setVersion] = useState(0)

  useEffect(() => {
    const alCambiar = () => setRuta(leerRuta())
    window.addEventListener('hashchange', alCambiar)
    return () => window.removeEventListener('hashchange', alCambiar)
  }, [])

  const ir = useCallback((hash) => {
    window.location.hash = hash
    window.scrollTo(0, 0)
  }, [])

  return (
    <ProveedorAvisos>
      <main className="min-h-screen bg-slate-950 font-sans text-slate-100">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8">
          <div className="mb-6 flex justify-end">
            <SesionDesarrollo onCambio={() => setVersion((v) => v + 1)} />
          </div>
          {ruta.vista === 'caso' ? (
            <DetalleCaso key={`${ruta.idCaso}-${version}`} idCaso={ruta.idCaso} version={version} onVolver={() => ir('#/casos')} />
          ) : (
            <CasosAsignados version={version} onAbrir={(id) => ir(`#/casos/${id}`)} />
          )}
        </div>
      </main>
    </ProveedorAvisos>
  )
}
