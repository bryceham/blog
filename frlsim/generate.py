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
	
	@property
	def number(self):
		if 'number' in self.metadata:
			return self.metadata['number']
		return int(self.code[1:4])
	
	@property
	def year(self):
		if 'year' in self.metadata:
			return self.metadata['year']
		return 2022

	@property
	def category(self):
		if 'category' in self.metadata:
			return self.metadata['category']
		return "No category"
	
	@property
	def author(self):
		if 'author' in self.metadata:
			return self.metadata['author']
		return "Unknown"
	
	@property
	def url(self):
		if 'url' in self.metadata:
			return self.metadata['url']
		return "Unknown"
	
	@property
	def formats(self):
		return [filename.split('.')[1] for filename in sorted(os.listdir(os.path.join('data', self.FOLDER_NAME))) if filename.startswith(self.code)]
	
	@property
	def can_render(self):
		if self.content:
			return True
		return False
	
	def render(self):
		if self.content:
			return Markup(markdown(self.content))
		return None

	@classmethod
	def from_file(cls, code):
		data = frontmatter.load(os.path.join('data', cls.FOLDER_NAME, code + '.md'))
		return cls(code, data.metadata, data.content.strip())

class Book(Document):
	FOLDER_NAME = 'books'
	
	def __init__(self, code=None, metadata=None, content=None):
		super().__init__(code, metadata, content)

def generate(core):
	# Read blog posts
	books = []
	for filename in sorted(os.listdir(os.path.join('data', 'books'))):
		if filename.endswith('.md'):
			book = Book.from_file(filename[:-3])
			books.append(book)
	
	books_bycode = {book.code: book for book in books}
	
	# Indexes
	
	core.render('index.html', 'frlsim/index.html', books=books)
	core.render('blog/', 'frlsim/acts_bydate.html', books=books)
	
	# Blog posts
	for book in books:
		core.render('blog/{}/'.format(book.number), 'frlsim/act_view.html', book=book, books_bycode=books_bycode)
		if book.url:
			core.render('{}/'.format(book.url), 'frlsim/act_view.html', book=book, books_bycode=books_bycode)

	# Other pages

	core.render('about/', 'frlsim/about.html')
	core.render('404.html', 'frlsim/404.html')