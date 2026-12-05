import { useState } from 'react';
import SelectField from '../components/SelectField';
import { ROLES_OPERATIVOS_OPTIONS } from '../data/mockUdintData';

export default function AltaUsuarios({ usuarios, onCrearUsuario }) {
  const [nuevoUsuarioForm, setNuevoUsuarioForm] = useState({
    nombre_completo: '',
    correo: '',
    rol: 'INVESTIGADOR',
  });

  function handleSubmit(event) {
    event.preventDefault();
    const created = onCrearUsuario(nuevoUsuarioForm);
    if (created) {
      setNuevoUsuarioForm({
        nombre_completo: '',
        correo: '',
        rol: 'INVESTIGADOR',
      });
    }
  }

  return (
    <section className="space-y-5 rounded-lg border border-slate-800 bg-slate-900 p-5 sm:p-6">
      {/* Encabezado de Registro de Usuarios */}
      <div>
        <h2 className="text-base font-bold uppercase tracking-wide text-slate-100 sm:text-lg">
          REGISTRO OBLIGATORIO DE USUARIOS INSTITUCIONALES
        </h2>
        <p className="mt-1 text-xs text-slate-400 sm:text-sm">
          Válido exclusivamente para personal con dominio verificado de la
          institución.
        </p>
      </div>

      {/* Formulario de Alta de Credenciales */}
      <form
        onSubmit={handleSubmit}
        className="space-y-4 rounded-lg border border-slate-800 bg-slate-950/75 p-4 sm:p-6"
      >
        <div>
          <label
            htmlFor="usuario-nombre"
            className="mb-1.5 block text-xs font-medium text-slate-400"
          >
            Nombre Completo del Servidor
          </label>
          <input
            id="usuario-nombre"
            type="text"
            required
            value={nuevoUsuarioForm.nombre_completo}
            onChange={(event) =>
              setNuevoUsuarioForm((prev) => ({
                ...prev,
                nombre_completo: event.target.value,
              }))
            }
            placeholder="Ej. Dr. Armando Sifuentes"
            className="w-full rounded-md border border-slate-800 bg-slate-900 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none"
          />
        </div>

        <div>
          <label
            htmlFor="usuario-correo"
            className="mb-1.5 block text-xs font-medium text-slate-400"
          >
            Correo Electrónico Institucional (Estricto)
          </label>
          <input
            id="usuario-correo"
            type="email"
            required
            value={nuevoUsuarioForm.correo}
            onChange={(event) =>
              setNuevoUsuarioForm((prev) => ({
                ...prev,
                correo: event.target.value,
              }))
            }
            placeholder="usuario@upslp.edu.mx"
            className="w-full rounded-md border border-slate-800 bg-slate-900 px-3 py-2 font-mono text-sm text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none"
          />
        </div>

        <SelectField
          id="usuario-rol"
          label="Rol Operativo Asignado"
          value={nuevoUsuarioForm.rol}
          options={ROLES_OPERATIVOS_OPTIONS}
          onChange={(event) =>
            setNuevoUsuarioForm((prev) => ({
              ...prev,
              rol: event.target.value,
            }))
          }
        />

        <button
          type="submit"
          className="w-full rounded-md bg-cyan-600 px-4 py-2.5 text-sm font-semibold text-slate-100 transition-colors hover:bg-cyan-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400/70"
        >
          Dar de Alta Credenciales
        </button>
      </form>

      {/* Directorio de Credenciales Activas */}
      <div className="space-y-3 pt-1">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-100 sm:text-sm">
          DIRECTORIO DE CREDENCIALES ACTIVAS
        </h3>

        <div className="divide-y divide-slate-800/80 rounded-lg border border-slate-800 bg-slate-950/70">
          {usuarios.map((usuario) => (
            <div
              key={usuario.id_usuario}
              className="flex flex-wrap items-center justify-between gap-3 px-4 py-3.5"
            >
              <div className="min-w-0">
                <p className="text-sm font-bold text-slate-100">
                  {usuario.nombre_completo}
                </p>
                <p className="mt-0.5 font-mono text-xs text-slate-400">
                  {usuario.correo}
                </p>
              </div>

              <span className="shrink-0 rounded-md border border-slate-700/80 bg-slate-900 px-3 py-1 font-mono text-[11px] font-semibold uppercase tracking-wide text-cyan-400">
                {usuario.rol}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
