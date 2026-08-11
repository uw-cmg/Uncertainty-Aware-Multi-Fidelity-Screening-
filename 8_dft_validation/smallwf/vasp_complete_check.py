import os
import datetime
import time

def modification_date(filename):
    t = os.path.getmtime(filename)
    return datetime.datetime.fromtimestamp(t)

def vasp_complete_check(directory):
    completed = [] # have ' reached required accuracy' in OUTCAR
    completed_energy = []
    energy_without_entropy = []
    sigma_energy = []
    unconverged = [] # have OUTCAR but with 'aborting loop EDIFF was not reached (unconverged)'
    unconverged_energy = []
    unconverged_sigma_energy = []
    pending = [] # have INCAR in directory, don't have OUTCAR
    running = [] # have INCAR and OUTCAR, still updating but don't have ' reached required accuracy' in OUTCAR
    failed = [] # have INCAR and OUTCAR, but files are not updated longer than half an hour

    for dirpath, dirnames, filenames in os.walk(directory):
        if 'INCAR' in filenames:
            if 'OUTCAR' in filenames:
                with open(dirpath+'/OUTCAR', 'r') as fp:
                    out = fp.readlines()
                    is_converged = False
                    is_unconverged = False
                    
                    # Check for convergence
                    for nl in list(reversed(range(len(out)))):
                        if 'aborting loop because EDIFF is reached ' in out[nl]:
                            is_converged = True
                            break
                    
                    # Check for unconverged status - try multiple possible strings
                    for nl in list(reversed(range(len(out)))):
                        if 'aborting loop EDIFF was not reached (unconverged)' in out[nl]:
                            is_unconverged = True
                            print(f"Found unconverged pattern in {dirpath}: {out[nl].strip()}")
                            break
                    
                    if is_converged == True:
                        completed.append(dirpath)
                        for nl in list(reversed(range(len(out)))):
                            if 'free' in out[nl]:
                                completed_energy.append(float(out[nl].split()[-2]))
                                break
                        for nl in list(reversed(range(len(out)))):
                            if 'sigma' in out[nl]:
                                sigma_energy.append(float(out[nl].split()[-1]))
                                break
                    elif is_unconverged == True:
                        unconverged.append(dirpath)
                        # Extract energies for unconverged jobs too
                        for nl in list(reversed(range(len(out)))):
                            if 'free' in out[nl]:
                                unconverged_energy.append(float(out[nl].split()[-2]))
                                break
                        for nl in list(reversed(range(len(out)))):
                            if 'sigma' in out[nl]:
                                unconverged_sigma_energy.append(float(out[nl].split()[-1]))
                                break
                    else:
                        hours_from_last_modification = (time.time() - os.path.getmtime(dirpath+'/OUTCAR')) / 3600
                        if hours_from_last_modification < 0.5:
                            running.append(dirpath)
                        else:
                            failed.append(dirpath)
            else:
                pending.append(dirpath)

    job_fp = open(directory+"job.stat", "w")
    
    # Write completed jobs
    job_fp.write("COMPLETED: \n")
    for i in range(len(completed)):
        job_fp.write(' %-30s free energy: %.4f eV'%(completed[i], completed_energy[i])+'\n')
    for i in range(len(completed)):
        job_fp.write(' %-30s sigma->0 energy: %.4f eV'%(completed[i], sigma_energy[i])+'\n')
    for i in completed:
        job_fp.write(os.path.abspath(i)+'\n')
    
    # Write unconverged jobs
    job_fp.write('UNCONVERGED: \n')
    for i in range(len(unconverged)):
        if i < len(unconverged_energy):
            job_fp.write(' %-30s free energy: %.4f eV'%(unconverged[i], unconverged_energy[i])+'\n')
        else:
            job_fp.write(' %-30s free energy: N/A'%(unconverged[i])+'\n')
    for i in range(len(unconverged)):
        if i < len(unconverged_sigma_energy):
            job_fp.write(' %-30s sigma->0 energy: %.4f eV'%(unconverged[i], unconverged_sigma_energy[i])+'\n')
        else:
            job_fp.write(' %-30s sigma->0 energy: N/A'%(unconverged[i])+'\n')
    for i in unconverged:
        job_fp.write(os.path.abspath(i)+'\n')
    
    # Write other categories
    job_fp.write('PENDING (or have not been submitted): \n')
    for i in pending:
        job_fp.write(' '+i+'\n')
    
    job_fp.write('RUNNING: \n')
    for i in running:
        job_fp.write(' '+i+'\n')
    
    job_fp.write('FAILED: \n')
    for i in failed:
        job_fp.write(' '+i+'\n')
        job_fp.write(' '+str(modification_date(i+"/OUTCAR"))+'\n')
        job_fp.write(' '+os.path.abspath(i)+'\n')
        with open(i+"/out", 'r') as out_fp:
            out_bulk = out_fp.readlines()
            job_fp.write(' '+out_bulk[-1]+'\n')
    
    job_fp.close()

if __name__ == '__main__':
    vasp_complete_check('./')