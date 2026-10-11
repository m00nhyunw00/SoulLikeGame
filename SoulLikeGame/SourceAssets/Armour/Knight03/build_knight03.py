from pathlib import Path
exec(compile((Path(__file__).parent / 'build_revision.py').read_text(), str(Path(__file__).parent / 'build_revision.py'), 'exec'), globals())
