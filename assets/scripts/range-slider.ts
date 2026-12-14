import { createDrag } from './drag'

export type RangeSliderOptions = {
    value?: number
    min?: number
    max?: number
    onChange?: (val: number) => void
    onDragStart?: (val: number) => void
    onDragEnd?: (val: number) => void
}

export type RangeSlider = {
    element: HTMLElement
    getValue: () => number
    setValue: (value: number) => void
}

export function createRangeSlider(options: RangeSliderOptions): RangeSlider {
    const min = options.min || 0
    const max = options.max || 0
    const onChange = options.onChange
    const onDragStart = options.onDragStart
    const onDragEnd = options.onDragEnd
    const length = max - min

    let value: number | null = null

    const thumb = document.createElement('div')
    thumb.className = 'range-slider__thumb'

    const range = document.createElement('div')
    range.className = 'range-slider__range'
    range.appendChild(thumb)

    const slider = document.createElement('div')
    slider.className = 'range-slider'
    slider.appendChild(range)

    let queuedValue: number | null = null

    function sync() {
        range.style.maxWidth =
            (((value! - min) * 100) / length).toFixed(2) + '%'
        if (onChange) onChange(value!)
    }

    function setValue(nextValue: number) {
        const clampedValue =
            nextValue < min ? min : nextValue > max ? max : nextValue
        if (clampedValue === value) return
        if (queuedValue === null) {
            value = clampedValue
            setTimeout(() => {
                if (queuedValue !== null && value !== queuedValue) {
                    value = queuedValue
                    sync()
                }
                queuedValue = null
            }, 50)
            sync()
        }
        queuedValue = clampedValue
    }

    function setValueByPosition(position: number) {
        const rect = slider.getBoundingClientRect()
        setValue(((position - rect.left) * length) / rect.width + min)
    }

    createDrag({
        element: slider,
        onStart(point) {
            if (onDragStart) onDragStart(value!)
            setValueByPosition(point.x)
        },
        onMove(point) {
            setValueByPosition(point.x)
        },
        onEnd() {
            if (onDragEnd) onDragEnd(value!)
        },
    })

    setValue(options.value || min)

    return {
        element: slider,
        getValue() {
            return value!
        },
        setValue(nextValue: number) {
            setValue(nextValue)
        },
    }
}
