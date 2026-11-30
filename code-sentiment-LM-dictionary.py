# Download the Loughran-McDonald Master Dictionary directly into
# Python with pandas. The dictionary's homepage is
# https://sraf.nd.edu/loughranmcdonald-master-dictionary/ and the
# download link below is taken from that page. If the link ever
# changes, copy the current one from the homepage.
import pandas as pd

url = ('https://drive.google.com/uc?export=download'
       '&id=1iq2RUf8qGFEAk1g8wQntP3habOnR3fXF')
DF = pd.read_csv(url)

# Each row is one word. The eight categories are stored in the
# columns 'Negative', 'Positive', 'Uncertainty', 'Litigious',
# 'Strong_Modal', 'Weak_Modal', 'Constraining', and 'Complexity'. The
# entries are not zeros and ones: a word belongs to a category if the
# entry is positive, and the entry is the year in which the word was
# added to the category (a negative entry means the word was later
# removed). This convention trips up many first-time users.
print(DF.columns.tolist())
print(DF[['Word', 'Negative', 'Positive', 'Uncertainty']].head())

# Build the word lists. We also convert the words to lowercase so
# they can be matched against lowercased document tokens later.
negative = set(DF.loc[DF['Negative'] > 0, 'Word'].str.lower())
positive = set(DF.loc[DF['Positive'] > 0, 'Word'].str.lower())
uncertainty = set(DF.loc[DF['Uncertainty'] > 0, 'Word'].str.lower())
print(f'{len(negative)} negative, {len(positive)} positive, '
      f'{len(uncertainty)} uncertainty words')

# A few examples of words you would only expect in a dictionary that
# was built from financial documents.
print('restructuring' in negative, 'impairment' in negative,
      'approximately' in uncertainty)

# Save the dictionary locally so the other scripts in this chapter do
# not need to download it again.
DF.to_csv('data-LM-master-dictionary.csv', index=False)
