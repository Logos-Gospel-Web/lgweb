import { listen } from './events'
import { createRangeSlider } from './range-slider'

function createAudioPlayer(player: HTMLAudioElement) {
    const playerParent = player.parentElement
    if (!playerParent) return

    function timeString(t: number) {
        const m = Math.floor(t / 60)
        const s = Math.floor(t % 60)
        return ('00' + m).slice(-2) + ':' + ('00' + s).slice(-2)
    }

    const container = document.createElement('div')
    container.className = 'audio'

    const playPauseButton = document.createElement('div')
    playPauseButton.className = 'audio__item audio__button audio__play-pause'
    container.appendChild(playPauseButton)

    const playPauseIcon = document.createElement('span')
    playPauseIcon.className = 'icon icon--play'
    playPauseButton.appendChild(playPauseIcon)

    const currentTimeLabel = document.createElement('div')
    currentTimeLabel.className = 'audio__item audio__time'
    currentTimeLabel.textContent = '00:00'
    container.appendChild(currentTimeLabel)

    const seekBarContainer = document.createElement('div')
    seekBarContainer.className =
        'audio__item audio__slider audio__slider--control'
    container.appendChild(seekBarContainer)

    let wasPlaying = true
    let hasEnded = true

    const seekSlider = createRangeSlider({
        max: 1000,
        onDragStart() {
            wasPlaying = !player.paused
            if (wasPlaying) {
                pause()
            }
        },
        onDragEnd(val) {
            if (hasEnded) {
                hasEnded = val >= 1000
                if (!hasEnded) {
                    play()
                }
            }
            if (wasPlaying && !hasEnded) {
                play()
            }
        },
        onChange(val) {
            if (player.paused) {
                const nextTime = (val * player.duration) / 1000
                if (nextTime === nextTime) player.currentTime = nextTime
            }
        },
    })

    seekBarContainer.appendChild(seekSlider.element)

    const durationLabel = document.createElement('div')
    durationLabel.className = 'audio__item audio__time'
    durationLabel.textContent = player.readyState
        ? timeString(player.duration)
        : '00:00'
    container.appendChild(durationLabel)

    const volumeButton = document.createElement('div')
    volumeButton.className = 'audio__item audio__button audio__volume'
    container.appendChild(volumeButton)

    const volumeIcon = document.createElement('span')
    volumeIcon.className = 'icon icon--volume-high'
    volumeButton.appendChild(volumeIcon)

    const volumeBar = document.createElement('div')
    volumeBar.className = 'audio__item audio__slider audio__slider--volume'
    container.appendChild(volumeBar)

    let prevVolume = 0
    const volumeSlider = createRangeSlider({
        max: 1,
        value: 1,
        onChange(val) {
            if (val === 0) {
                volumeIcon.className = 'icon icon--volume-mute'
            } else if (val < 0.3) {
                volumeIcon.className = 'icon icon--volume-low'
            } else if (val < 0.7) {
                volumeIcon.className = 'icon icon--volume-medium'
            } else {
                volumeIcon.className = 'icon icon--volume-high'
            }
            player.volume = val
        },
        onDragEnd(val) {
            if (val) {
                prevVolume = val
            }
        },
    })
    volumeBar.appendChild(volumeSlider.element)

    listen(volumeButton, 'click', () => {
        const currentVolume = volumeSlider.getValue()
        if (currentVolume) {
            prevVolume = currentVolume
            volumeSlider.setValue(0)
        } else {
            volumeSlider.setValue(prevVolume || 1)
        }
    })

    listen(player, 'timeupdate', () => {
        const currentTime = player.currentTime
        const duration = player.duration
        currentTimeLabel.textContent = timeString(currentTime)
        if (!player.paused) {
            seekSlider.setValue((currentTime * 1000) / duration)
        }
    })

    listen(player, 'ended', () => {
        pause()
        seekSlider.setValue(1000)
        hasEnded = true
    })

    listen(player, 'loadedmetadata', () => {
        durationLabel.textContent = timeString(player.duration)
    })

    function play() {
        playPauseIcon.className = 'icon icon--pause'
        hasEnded = false
        player.play()
    }

    function pause() {
        playPauseIcon.className = 'icon icon--play'
        player.pause()
    }

    listen(playPauseButton, 'click', () => {
        if (player.readyState) {
            if (player.paused) {
                play()
            } else {
                pause()
            }
        }
    })

    playerParent.insertBefore(container, player)
}

const players = document.querySelectorAll<HTMLAudioElement>('.audio__native')

for (let i = 0, n = players.length; i < n; i += 1) {
    createAudioPlayer(players[i]!)
}
