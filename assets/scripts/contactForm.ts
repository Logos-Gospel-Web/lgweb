const extraInput = document.querySelector<HTMLInputElement>(
    '.contact__input--first',
)

if (extraInput) {
    setInterval(() => {
        // clear the auxiliary field in case of autocomplete
        extraInput.value = ''
    }, 1000)
}

export {}
