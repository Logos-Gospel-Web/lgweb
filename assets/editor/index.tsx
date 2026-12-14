import { createRoot } from 'react-dom/client'
import RichtextEditor from './RichtextEditor'

function initializeExistingTextarea() {
    const textareas = document.querySelectorAll(
        '.richtext-editor__field:not([aria-hidden])',
    )
    for (const textarea of Array.from(textareas)) {
        const isInsideEmptyInlineForm = textarea.closest('.grp-empty-form')
        if (!isInsideEmptyInlineForm) {
            initializeEditor(textarea as HTMLTextAreaElement)
        }
    }
}

function listenForDynamicTextarea() {
    const inlineGroups = document.querySelectorAll('.grp-items')
    const observer = new MutationObserver(() => initializeExistingTextarea())
    for (const inlineGroup of Array.from(inlineGroups)) {
        observer.observe(inlineGroup, { childList: true })
    }
}

function initializeEditor(element: HTMLTextAreaElement) {
    const container = document.createElement('div')
    const { name, value } = element
    element.replaceWith(container)
    const root = createRoot(container)
    root.render(<RichtextEditor name={name} content={value} />)
}

addEventListener('DOMContentLoaded', () => {
    initializeExistingTextarea()
    listenForDynamicTextarea()
})
