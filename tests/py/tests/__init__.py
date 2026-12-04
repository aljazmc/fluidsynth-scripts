"""The Python tests, one test a file. unittest discover finds them here, as a
package, and puts tests/py first on sys.path, so they import the helpers
there: load_common, meter, midi_reader, name_taken, pianos, project_sources,
rendering.

Run all: python3 -m unittest discover tests/py
Run one: python3 -m unittest discover tests/py -p test_tempo.py
"""
