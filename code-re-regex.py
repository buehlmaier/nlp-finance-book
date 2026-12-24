# This file contains a few examples of how to use the re module and
# how to deal with regular expressions.
import re                       #  Import 're' module.

# Replace pattern in string.
re.sub(r'H', 'h', 'Hello world!')
re.sub(r'\s+', ' ', 'This     is a  \t  \n  test')

# Simple tokenization.
re.split(r'\s+', 'This is a   test.')
re.split(r'\W+', 'This is a   test.')
# Split into sentences.
re.split(r'[.?!]', "Hello world! Let's write regex. Isn't this great?")

re.match(r'abc', 'abcdef')       # Match starting at beginning of string.
re.match(r'bc', 'abcdef')        # Match starting at beginning of string.
re.match(r'\w+', 'Hello world!') # Match a word.
re.match(r'[a-z0-9 ]+', 'lowercase and nums like 8, but no commas.')

re.search(r'cde', 'abcdef') # Will also match in the middle of string.
m = re.search(r'coconuts', 'I love coconuts.')
print(m.start(), m.end())       # Print start and end indices.
# Find square bracket containing a word (but no space or anything else).
re.search(r'\[\w+\]', 'Hello [wind bla] this is [nice].')

re.findall(r'\w+', 'This is a   test.') # Find all words.
# Find all capitalized words.
re.findall(r'[A-Z]\w*', 'Hello world, I love Hong Kong.')
re.findall(r'\d+', 'The novel 1984 was published in 1949.')
# Match digits and alphabetic characters.
re.findall(r'\d+|[A-Za-z]+', 'Hello, there are 30 cats!')

# Use groups `()` to capture strings that match the groups and ignore
# the rest of the string outside the groups. Result will be a list of
# strings (if one group) or a list of tuples (if multiple groups).
re.findall(r'\w+(abc\d+)=\s+', 'hello_abc7= abc8= hello_abc9=')
re.findall(r'(\w+)=(\d+)', 'The option has price=7 and strike=30.')

# Word boundary `\b`: match a whole word only.
text = 'The cost rose. Higher costs are costly.'
re.findall(r'cost', text)      # Also in 'costs' and 'costly'.
re.findall(r'\bcost\b', text)  # Only the word 'cost'.
re.findall('\bcost\b', text)   # No `r`: backspace, finds nothing.
# A hyphen is not a word character, so this finds 'cost' as well.
re.findall(r'\bcost\b', 'A low-cost airline.')
