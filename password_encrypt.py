from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.types import PrivateKeyTypes,PublicKeyTypes



def load_private_key(keystr:str) -> PrivateKeyTypes:
    keystr = keystr.strip()
    prefix = "-----BEGIN RSA PRIVATE KEY-----"
    suffix = "-----END RSA PRIVATE KEY-----"
    if not keystr.startswith("-----"):
        keystr = prefix + "\n" + keystr + "\n" + suffix
    if not keystr.startswith(prefix):
        raise Exception('key format error.')
    prefix_len = len(prefix)
    if keystr[prefix_len] != '\n' or keystr[prefix_len] != '\r':
        raise Exception('key format error.')
    key = serialization.load_pem_private_key(keystr.encode(encoding="utf-8"),
                                             password=None,
                                             backend=default_backend
                                             )
    return key

def load_public_key(keystr) -> PublicKeyTypes:
    keystr = keystr.strip()
    prefix = "-----BEGIN RSA PUBLIC KEY-----"
    suffix = "-----END RSA PUBLIC KEY-----"
    if not keystr.startswith("-----"):
        keystr = prefix + "\n" + keystr + "\n" + suffix
    if not keystr.startswith(prefix):
        raise Exception('key format error.')
    prefix_len = len(prefix)
    if keystr[prefix_len] != '\n' or keystr[prefix_len] != '\r':
        raise Exception('key format error.')
    key = serialization.load_pem_public_key(keystr.encode(encoding="utf-8"),
                                             backend=default_backend
                                             )
    return key

def bytes_to_hex(s:bytes):
    # return ''.join(['%02x'%(c) for c in s])
    return s.hex()

def rsa_encrypt(public_key:str, data:str) -> str:
    """
    对一般明文进行加密
    加密后的bytes转化位16进制字符串并返回
    """
    key:PublicKeyTypes = load_public_key(public_key)
    ret:bytes = key.encrypt(data.encode(encoding='utf-8'), padding=padding.PKCS1v15())
    return bytes_to_hex(ret)

def rsa_decrypt(private_key:str, data:str) -> str:
    """
    data: 16进制加密的字符串
    """
    key:PrivateKeyTypes = load_private_key(private_key)
    data:bytes = bytes.fromhex(data)
    ret:bytes = key.decrypt(data, 
                        padding=padding.PKCS1v15()
    )
    return ret.decode(encoding='utf-8')


def pw_encrypt(public_key:str, data:str) -> str:
    """
    对密码进行加密
    """
    ret = rsa_encrypt(public_key, data)
    ret = "ffffff02" + ret
    return ret
    

def pw_decrypt(private_key:str, data:str) -> str:
    """
    对密码进行解密
    """
    prefix = "ffffff02"
    if not data.startswith(prefix):
        raise Exception("encrypted password format error.")
    
    ret = rsa_decrypt(private_key, data[len(prefix):])
    return ret
