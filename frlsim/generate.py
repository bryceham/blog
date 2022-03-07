import frontmatter
import hashlib
from jinja2 import Markup
from markdown import markdown
import os
import subprocess

class Document:
	def __init__(self, code=None, metadata=None, content=None):
		self.code = code
		self.metadata = metadata
		self.content = content
		
		self.autoconverted = {}
	
	@property
	def number(self):
		if 'number' in self.metadata:
			return self.metadata['number']
		return int(self.code[-5:])
	
	@property
	def year(self):
		if 'year' in self.metadata:
			return self.metadata['year']
		return int(self.code[1:5])

	@property
	def genre(self):
		if 'genre' in self.metadata:
			return self.metadata['genre']
		return "No genre"
	
	@property
	def formats(self):
		return [filename.split('.')[1] for filename in sorted(os.listdir(os.path.join('data', self.FOLDER_NAME))) if filename.startswith(self.code)]
	
	@property
	def can_render(self):
		if self.content:
			return True
		if 'html' in self.autoconverted:
			return True
		if 'md' in self.autoconverted:
			return True
		if 'txt' in self.autoconverted:
			return True
		return False
	
	def render(self):
		if self.content:
			return Markup(markdown(self.content))
		if 'html' in self.autoconverted:
			with open(self.autoconverted['html'], 'r') as f:
				return Markup(f.read())
		if 'md' in self.autoconverted:
			with open(self.autoconverted['md'], 'r') as f:
				return Markup(markdown(f.read()))
		if 'txt' in self.autoconverted:
			with open(self.autoconverted['txt'], 'r') as f:
				return Markup('<pre style="max-height: 80vh; overflow: scroll;">' + f.read() + '</pre>')
		return None
	
	def autoconvert(self):
		formats = self.formats
		if 'docx' in formats:
			args = ['pandoc', os.path.join('data', self.FOLDER_NAME, self.code + '.docx'), '-t', 'html5', '--self-contained']
			out_format = 'html'
		elif 'odt' in formats:
			args = ['pandoc', os.path.join('data', self.FOLDER_NAME, self.code + '.odt'), '-t', 'html5', '--self-contained']
			out_format = 'html'
		elif 'pdf' in formats:
			args = ['pdftotext', '-layout', os.path.join('data', self.FOLDER_NAME, self.code + '.pdf'), '-']
			out_format = 'txt'
		else:
			return None
		
		m = hashlib.sha256()
		m.update(' '.join(args).encode('utf-8'))
		out_file = os.path.join('cache', self.code + '.' + m.hexdigest() + '.' + out_format)
		os.makedirs(os.path.dirname(out_file), exist_ok=True)
		
		if os.path.exists(out_file):
			print('Using cached {} for {}'.format(out_file, ' '.join(args)))
		else:
			print('Running {}'.format(' '.join(args)))
			result = subprocess.run(args, capture_output=True, encoding='utf-8')
			with open(out_file, 'w') as f:
				print(result.stdout, file=f)
		
		self.autoconverted[out_format] = out_file
		
		return out_format
	
	@classmethod
	def from_file(cls, code):
		data = frontmatter.load(os.path.join('data', cls.FOLDER_NAME, code + '.md'))
		return cls(code, data.metadata, data.content.strip())

class Book(Document):
	FOLDER_NAME = 'acts'
	
	def __init__(self, code=None, metadata=None, content=None):
		super().__init__(code, metadata, content)
		
		self.amended_by = []
		self.repealed_by = []
		self.compilations = []
		self.instruments = []

class Compilation(Document):
	FOLDER_NAME = 'compilations'
	
	def __init__(self, code=None, metadata=None, content=None):
		super().__init__(code, metadata, content)
		
		self.principal = None
		self.upto = None
	
	@classmethod
	def from_file(cls, code, books_bycode):
		compilation = super().from_file(code)
		compilation.principal = books_bycode[compilation.metadata['principal']]
		compilation.upto = books_bycode[compilation.metadata['upto']]
		return compilation

class Instrument(Document):
	FOLDER_NAME = 'instruments'
	
	def __init__(self, code=None, metadata=None, content=None):
		super().__init__(code, metadata, content)
		
		self.made_under = None
		self.amended_by = []
		self.repealed_by = []
	
	@classmethod
	def from_file(cls, code, books_bycode):
		instrument = super().from_file(code)
		if instrument.metadata['made_under'] in books_bycode:
			instrument.made_under = books_bycode[instrument.metadata['made_under']]
		return instrument

def generate(core):
	# Read Books
	
	books = []
	for filename in sorted(os.listdir(os.path.join('data', 'acts'))):
		if filename.endswith('.md'):
			book = Book.from_file(filename[:-3])
			books.append(book)
			
			# Convert to text
			if not book.content:
				book.autoconvert()
	
	books_bycode = {book.code: book for book in books}
	
	for book in books:
		if 'amends' in book.metadata:
			for reference in book.metadata['amends']:
				if len(reference.split()) == 1:
					books_bycode[reference].amended_by.append(book)
		if 'repeals' in book.metadata:
			for reference in book.metadata['repeals']:
				if len(reference.split()) == 1:
					books_bycode[reference].repealed_by.append(book)
	
	# Read Compilations
	
	compilations = []
	for filename in sorted(os.listdir(os.path.join('data', 'compilations'))):
		if filename.endswith('.md'):
			compilation = Compilation.from_file(filename[:-3], books_bycode)
			compilations.append(compilation)
			books_bycode[compilation.code] = compilation
			
			# Convert to text
			if not compilation.content:
				compilation.autoconvert()
	
	for compilation in compilations:
		compilation.principal.compilations.append(compilation)
	
	# Read Instruments
	
	instruments = []
	for filename in sorted(os.listdir(os.path.join('data', 'instruments'))):
		if filename.endswith('.md'):
			instrument = Instrument.from_file(filename[:-3], books_bycode)
			instruments.append(instrument)
			books_bycode[instrument.code] = instrument
			
			# Convert to text
			if not instrument.content:
				instrument.autoconvert()
	
	for instrument in instruments:
		if instrument.made_under:
			instrument.made_under.instruments.append(instrument)
		if 'amends' in instrument.metadata:
			for reference in instrument.metadata['amends']:
				if len(reference.split()) == 1:
					books_bycode[reference].amended_by.append(instrument)
		if 'repeals' in instrument.metadata:
			for reference in instrument.metadata['repeals']:
				if len(reference.split()) == 1:
					books_bycode[reference].repealed_by.append(instrument)
	
	# Indexes
	
	core.render('index.html', 'frlsim/index.html')
	core.render('acts/bydate/', 'frlsim/acts_bydate.html', books=books)
	core.render('acts/bytitle/', 'frlsim/acts_bytitle.html', books=books)
	core.render('acts/bygenre/', 'frlsim/books_bygenre.html', books=books)
	core.render('acts/inforce/bytitle/', 'frlsim/acts_inforce_bytitle.html', books=[book for book in books if not book.repealed_by])
	# core.render('acts/compilations/bytitle/', 'frlsim/acts_compilations_bytitle.html', compilations=compilations)
	# core.render('instruments/bydate/', 'frlsim/instruments_bydate.html', instruments=instruments)
	# core.render('instruments/bytitle/', 'frlsim/instruments_bytitle.html', instruments=instruments)
	
	# Books
	
	for book in books:
		core.render('book/{}/'.format(book.code), 'frlsim/act_view.html', book=book, books_bycode=books_bycode)
		for format in book.formats:
			core.copy('book/{0}/download/{0}.{1}'.format(book.code, format), 'data/acts/{}.{}'.format(book.code, format))
		for format, out_file in book.autoconverted.items():
			core.copy('book/{0}/download/{0}.auto.{1}'.format(book.code, format), out_file)
	
	# Compilation
	
	# for compilation in compilations:
	# 	core.render('legislation/compilation/{}/'.format(compilation.code), 'frlsim/compilation_view.html', compilation=compilation)
	# 	for format in compilation.formats:
	# 		core.copy('legislation/compilation/{0}/download/{0}.{1}'.format(compilation.code, format), 'data/compilations/{}.{}'.format(compilation.code, format))
	# 	for format, out_file in compilation.autoconverted.items():
	# 		core.copy('legislation/compilation/{0}/download/{0}.auto.{1}'.format(compilation.code, format), out_file)
	
	# Instrument
	
	# for instrument in instruments:
	# 	core.render('legislation/instrument/{}/'.format(instrument.code), 'frlsim/instrument_view.html', instrument=instrument, books_bycode=books_bycode)
	# 	for format in instrument.formats:
	# 		core.copy('legislation/instrument/{0}/download/{0}.{1}'.format(instrument.code, format), 'data/instruments/{}.{}'.format(instrument.code, format))
	# 	for format, out_file in instrument.autoconverted.items():
	# 		core.copy('legislation/instrument/{0}/download/{0}.auto.{1}'.format(instrument.code, format), out_file)
