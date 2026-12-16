from getpass import getpass
from pwdlib import PasswordHash

clave = getpass("Contraseña del admin: ")
print(PasswordHash.recommended().hash(clave))