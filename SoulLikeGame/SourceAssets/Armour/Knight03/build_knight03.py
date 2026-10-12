from pathlib import Path
exec(compile((Path(__file__).parent / 'build_revision.py').read_text(), str(Path(__file__).parent / 'build_revision.py'), 'exec'), globals())
WHITE_DESIGN_BASE=Path(__file__).parent/'Knight03_Construction.blend'
exec(compile((Path(__file__).parent/'redesign_white_knight.py').read_text(),str(Path(__file__).parent/'redesign_white_knight.py'),'exec'),globals())
