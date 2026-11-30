/**
 * Mensajes de validación de formularios en español.
 *
 * Los navegadores muestran sus propios mensajes ("Please select an item in the
 * list.") según el idioma con que estén instalados, no según el idioma del
 * sitio. Este módulo reemplaza esos textos por versiones en español para que
 * los lectores de pantalla, como NVDA, los lean de forma consistente.
 */

type CampoValidable = HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement

function esCampoValidable(target: EventTarget | null): target is CampoValidable {
  return (
    target instanceof HTMLInputElement ||
    target instanceof HTMLTextAreaElement ||
    target instanceof HTMLSelectElement
  )
}

/** Devuelve en español el mensaje que corresponde al estado de validación. */
export function mensajeValidacionEnEspanol(campo: CampoValidable): string {
  const validez = campo.validity

  if (validez.valueMissing) {
    if (campo instanceof HTMLSelectElement) {
      return 'Selecciona una opción de la lista.'
    }
    if (campo instanceof HTMLInputElement) {
      if (campo.type === 'checkbox') return 'Marca esta casilla para continuar.'
      if (campo.type === 'radio') return 'Selecciona una opción.'
    }
    return 'Completa este campo.'
  }

  if (validez.typeMismatch) {
    if (campo instanceof HTMLInputElement && campo.type === 'email') {
      return 'Ingresa un correo electrónico válido.'
    }
    if (campo instanceof HTMLInputElement && campo.type === 'url') {
      return 'Ingresa una dirección web válida.'
    }
    return 'Ingresa un valor con el formato correcto.'
  }

  if (validez.patternMismatch) return 'El formato ingresado no es válido.'
  if (validez.tooShort) return 'El texto es demasiado corto.'
  if (validez.tooLong) return 'El texto es demasiado largo.'
  if (validez.rangeUnderflow) return 'El valor es demasiado bajo.'
  if (validez.rangeOverflow) return 'El valor es demasiado alto.'
  if (validez.stepMismatch) return 'El valor no es válido.'
  if (validez.badInput) return 'Ingresa un valor válido.'

  return 'Revisa este campo.'
}

function manejarCampoInvalido(event: Event) {
  if (!esCampoValidable(event.target)) return
  event.target.setCustomValidity(mensajeValidacionEnEspanol(event.target))
}

function limpiarMensajePersonalizado(event: Event) {
  if (!esCampoValidable(event.target)) return
  event.target.setCustomValidity('')
}

/**
 * Instala los mensajes en español para todos los formularios de la aplicación.
 * Llámalo una sola vez al iniciar la app.
 */
export function instalarMensajesValidacionEnEspanol(): void {
  document.addEventListener('invalid', manejarCampoInvalido, true)
  document.addEventListener('input', limpiarMensajePersonalizado, true)
  document.addEventListener('change', limpiarMensajePersonalizado, true)
}
