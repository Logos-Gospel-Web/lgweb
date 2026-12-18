import { supportsPassiveListener } from './capabilities'

export function listen<K extends keyof DocumentEventMap>(
    elem: Document,
    event: K,
    listener: (ev: DocumentEventMap[K]) => void,
    passive?: boolean,
): void
export function listen<K extends keyof WindowEventMap>(
    elem: Window,
    event: K,
    listener: (ev: WindowEventMap[K]) => void,
    passive?: boolean,
): void
export function listen<K extends keyof HTMLElementEventMap>(
    elem: HTMLElement,
    event: K,
    listener: (ev: HTMLElementEventMap[K]) => void,
    passive?: boolean,
): void
export function listen<K extends keyof ElementEventMap>(
    elem: Element,
    event: K,
    listener: (ev: ElementEventMap[K]) => void,
    passive?: boolean,
): void
export function listen(
    elem: any,
    event: string,
    listener: (ev: any) => void,
    passive?: boolean,
) {
    const options =
        supportsPassiveListener && passive !== undefined ? { passive } : false
    elem.addEventListener(event, listener, options)
}

export function listenAll<K extends keyof HTMLElementEventMap>(
    elements: NodeListOf<Element>,
    event: K,
    listener: (ev: HTMLElementEventMap[K]) => void,
    passive?: boolean,
) {
    const options =
        supportsPassiveListener && passive !== undefined ? { passive } : false
    elements.forEach((element) => {
        element.addEventListener(
            event as string,
            listener as EventListener,
            options,
        )
    })
}

// Stop propagation does not work here
export function delegate<K extends keyof HTMLElementEventMap>(
    selector: string,
    event: K,
    listener: (ev: HTMLElementEventMap[K]) => void,
    passive?: boolean,
) {
    const handler = (event: Event) => {
        let element = event.target as HTMLElement | null

        if (element) {
            element = element.closest(selector)
            if (element) {
                const syntheticEvent = Object.create(event)
                Object.defineProperties(syntheticEvent, {
                    target: { value: event.target },
                    currentTarget: { value: element },
                    preventDefault: {
                        value() {
                            event.preventDefault()
                        },
                    },
                })
                listener(syntheticEvent)
            }
        }
    }
    return listen(document.body, event, handler, passive)
}

export function listenAway(
    selector: string,
    event: keyof HTMLElementEventMap,
    listener: () => void,
    passive?: boolean,
) {
    const handler = (event: Event) => {
        let element = event.target as HTMLElement | null

        if (element) {
            element = element.closest(selector)
            if (!element) {
                listener()
            }
        }
    }
    return listen(document.body, event, handler, passive)
}
