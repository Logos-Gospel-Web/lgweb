from fontTools import subset

def create_font_subset(font_path, output_path, characters):
    subsetter = subset.Subsetter()
    subsetter.populate(text=characters)
    font = subset.load_font(font_path, subset.Options())
    subsetter.subset(font)
    font.save(output_path)
