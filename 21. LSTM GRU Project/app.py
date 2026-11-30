# app.py: next word prediction with an LSTM model trained on Macbeth
import pickle

import numpy as np
import streamlit as st
from tensorflow.keras.models import load_model
from tensorflow.keras.utils import pad_sequences


# Step 1: load the model and the tokenizer only once
@st.cache_resource
def load_assets():
    model = load_model('next_word_lstm.keras')
    with open('tokenizer.pickle', 'rb') as handle:
        tokenizer = pickle.load(handle)
    return model, tokenizer


model, tokenizer = load_assets()


# Step 2: same function as in the notebook
def predict_next_word(model, tokenizer, text, max_sequence_len):
    token_list = tokenizer.texts_to_sequences([text])[0]
    if len(token_list) >= max_sequence_len:
        token_list = token_list[-(max_sequence_len - 1):]
    token_list = pad_sequences([token_list], maxlen=max_sequence_len - 1, padding='pre')
    predicted = model.predict(token_list, verbose=0)
    predicted_word_index = int(np.argmax(predicted, axis=1)[0])
    return tokenizer.index_word.get(predicted_word_index)


# Step 3: the Streamlit page
st.title('Next Word Prediction With LSTM')
input_text = st.text_input('Enter a sequence of words', 'faire is foule, and foule is')

if st.button('Predict Next Word'):
    if input_text.strip():
        max_sequence_len = model.input_shape[1] + 1   # 13 + 1 = 14
        next_word = predict_next_word(model, tokenizer, input_text, max_sequence_len)
        st.write(f'Next word: **{next_word}**')
    else:
        st.warning('Please type a few words first.')
