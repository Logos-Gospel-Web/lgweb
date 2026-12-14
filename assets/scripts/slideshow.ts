import { createDrag } from './drag'
import { listenAll } from './events'

function registerSlideshow(slideshow: HTMLElement) {
    const slides = slideshow.getElementsByClassName('slideshow__item')
    const count = slides.length
    if (count === 1) return
    const interval = 5000
    const first = slides[0]!
    const last = slides[count - 1]!
    const firstClone = first.cloneNode(true)
    const lastClone = last.cloneNode(true)

    const track = document.createElement('div')
    track.className = 'slideshow__track'

    slideshow.insertBefore(track, first)
    slideshow.insertBefore(lastClone, first)
    slideshow.appendChild(firstClone)

    let currentIndex = 0
    let isAnimating = false
    let isDragging = false

    function sync() {
        track.style.marginLeft = -(currentIndex + 2) * 100 + '%'
        track.style.marginRight = '0'
    }

    sync()

    function move(by: number) {
        if (isAnimating || isDragging) return
        isAnimating = true
        currentIndex += by
        track.style.transitionDuration = '.3s'
        sync()
        setTimeout(() => {
            track.style.transitionDuration = ''
            if (currentIndex === count) {
                currentIndex = 0
                sync()
            } else if (currentIndex === -1) {
                currentIndex = count - 1
                sync()
            }
            isAnimating = false
        }, 300)
    }

    function startAutoplay() {
        if (interval > 0) {
            return setInterval(() => {
                move(1)
            }, interval)
        } else if (interval < 0) {
            return setInterval(() => {
                move(-1)
            }, -interval)
        } else {
            return null
        }
    }

    let autoplayTimer = startAutoplay()

    function stopAutoplay() {
        if (autoplayTimer !== null) {
            clearInterval(autoplayTimer)
            autoplayTimer = null
        }
    }

    let dragStartX = 0
    let dragOffset = 0
    let dragStartTime = 0

    function beginDrag(x: number) {
        isDragging = true
        stopAutoplay()
        dragStartX = x
        dragOffset = 0
        dragStartTime = Date.now()
    }

    function updateDragOffset() {
        track.style.marginRight = dragOffset + 'px'
    }

    function endDrag() {
        const width = slideshow.getBoundingClientRect().width
        isDragging = false
        const endTime = Date.now()
        const speed = dragOffset / (endTime - dragStartTime)
        const percent = dragOffset / width
        if (percent < 0) {
            if (percent < -0.5 || percent + (speed + 1) / 4 < -0.5) {
                move(1)
            } else {
                move(0)
            }
        } else if (percent > 0) {
            if (percent > 0.5 || percent + (speed - 1) / 4 > 0.5) {
                move(-1)
            } else {
                move(0)
            }
        } else {
            move(0)
        }
        if (autoplayTimer === null) {
            autoplayTimer = startAutoplay()
        }
    }

    createDrag({
        element: slideshow,
        onStart(point) {
            if (isAnimating || isDragging) return
            beginDrag(point.x)
        },
        onMove(point) {
            if (!isDragging) return
            dragOffset = point.x - dragStartX
            updateDragOffset()
        },
        onEnd(preventDefault) {
            if (!isDragging) return
            if (Math.abs(dragOffset) > 10) preventDefault()
            setTimeout(endDrag, 0)
        },
    })

    const anchors = slideshow.querySelectorAll('a')
    const suppressAnchorClick = (ev: Event) => {
        if (isDragging && Math.abs(dragOffset) > 10) {
            ev.preventDefault()
            ev.stopPropagation()
        }
    }
    listenAll(anchors, 'click', suppressAnchorClick)
}

const slideshow = document.querySelector<HTMLElement>('.slideshow')
if (slideshow) {
    registerSlideshow(slideshow)
}
