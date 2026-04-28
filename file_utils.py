CHUNK_SIZE = 256  # small so even tiny files get chunks

def split_file(data):
    return [data[i:i+CHUNK_SIZE] for i in range(0, len(data), CHUNK_SIZE)]

def merge_chunks(chunks):
    return b''.join(chunks)