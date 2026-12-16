import tensorflow as tf
m=tf.saved_model.load('hb')
print(list(m.signatures));print(m.signatures['serving_default'].structured_input_signature,m.signatures['serving_default'].structured_outputs)
print(dir(m))
