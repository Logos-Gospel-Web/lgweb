import { listen } from './events'

type Point = {
    x: number
    y: number
}

type DragOptions = {
    element: HTMLElement
    onStart: (point: Point) => void
    onMove: (point: Point) => void
    onEnd: (preventDefault: () => void) => void
}

function getPoint(event: MouseEvent | Touch): Point {
    return { x: event.clientX, y: event.clientY }
}

export function createDrag(options: DragOptions) {
    const element = options.element

    let isMouseDown = false
    listen(element, 'mousedown', (ev) => {
        isMouseDown = true
        options.onStart(getPoint(ev))
    })
    listen(document, 'mousemove', (ev) => {
        if (isMouseDown) {
            options.onMove(getPoint(ev))
        }
    })
    listen(document, 'mouseup', (ev) => {
        if (isMouseDown) {
            options.onEnd(() => {
                ev.preventDefault()
            })
            isMouseDown = false
        }
    })

    let touchCount = 0
    let isTouchDown = false
    function onTouchChange(ev: TouchEvent) {
        if (isTouchDown) {
            touchCount = ev.touches.length
            if (touchCount) {
                options.onMove(getPoint(ev.touches[0]!))
            } else {
                options.onEnd(() => {
                    ev.preventDefault()
                })
                isTouchDown = false
            }
        }
    }
    listen(element, 'touchstart', (ev) => {
        const point = getPoint(ev.touches[0]!)
        if (touchCount) {
            options.onMove(point)
        } else {
            options.onStart(point)
        }
        touchCount = ev.touches.length
        isTouchDown = true
    })
    listen(document, 'touchmove', onTouchChange)
    listen(document, 'touchend', onTouchChange)
    listen(document, 'touchcancel', onTouchChange)
}
