import numpy as np
import sys

input_dir = sys.argv[1]
fp = open(input_dir + '/LOCPOT', 'r')
main_body = fp.readlines()
fp.close()

main_body = [i.split() for i in main_body]
atom_total = np.asarray(main_body[6])
atom_num = np.sum(atom_total.astype(int))
main_body = main_body[9+atom_num:]

xgrid = int(main_body[0][0])
ygrid = int(main_body[0][1])
zgrid = int(main_body[0][2])
main_body = main_body[1:]

body = []
for i in main_body:
    for j in i:
        unit = float(j)
        body.append(unit)

body = np.asanyarray(body)
xygrid = xgrid * ygrid
body /= xygrid

elecstat = [0.0] * zgrid
for i in range(zgrid):
    elecstat[i] = np.sum(body[i*xygrid: (i+1)*xygrid])

# Test for flat region near the top
pos_80 = int(0.8 * zgrid)
pos_90 = int(0.9 * zgrid)
error_range = 0.05

value_80 = elecstat[pos_80]
value_90 = elecstat[pos_90]

test_flat = abs(value_80 - value_90) <= error_range

if test_flat: 
    vacuum_energy = value_90
else: 
    vacuum_energy = None

print(f"Vacuum energy: {value_90}")
print(f"Test flat (within {error_range}): {test_flat}")
print(f"Difference: {abs(value_80 - value_90):.6f}")
