import frontmatter
from jinja2 import Markup
from markdown import markdown
import os

class Act:
	def __init__(self, code=None, metadata=None, content=None):
		self.code = code
		self.metadata = metadata
		self.content = content
	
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
	def formats(self):
		return [filename.split('.')[1] for filename in sorted(os.listdir('data/acts')) if filename.startswith(self.code)]
	
	def render(self):
		return Markup(markdown(self.content))
	
	@classmethod
	def from_file(cls, code):
		data = frontmatter.load(os.path.join('data/acts', code + '.md'))
		return cls(code, data.metadata, data.content)

def generate(core):
	# Indexes
	
	acts = []
	for filename in sorted(os.listdir('data/acts')):
		if filename.endswith('.md'):
			acts.append(Act.from_file(filename[:-3]))
	
	core.render('legislation/', 'frlsim/index.html')
	core.render('legislation/acts/bydate/', 'frlsim/acts_bydate.html', acts=acts)
	core.render('legislation/acts/bytitle/', 'frlsim/acts_bytitle.html', acts=acts)
	
	# Act
	
	for act in acts:
		core.render('legislation/act/{}/'.format(act.code), 'frlsim/act_view.html', act=act)
		for format in act.formats:
			core.copy('legislation/act/{0}/download/{0}.{1}'.format(act.code, format), 'data/acts/{}.{}'.format(act.code, format))
