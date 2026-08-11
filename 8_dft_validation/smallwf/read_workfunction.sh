#!/usr/bin/env bash

# Enable debug mode and error handling
set -e  # Exit on any error
# set -x  # Uncomment to see each command as it executes

# Output file (header line, comma-separated)
echo "Composition,Surface_Index,Surface_Number,Fermi_level(eV),Vacuum_energy(eV),Work_Function(eV)" > workfunction_results.csv

# Loop over every subdirectory in the current folder
for dir in */; do
    dirname="${dir%/}"
    echo "Processing directory: $dirname"
    
    # Only proceed if OUTCAR exists in that folder
    if [[ -f "$dir/OUTCAR" ]]; then
        echo "  OUTCAR found"
        
        # Decompose folder name "Al8As1Ba4Si7_010_13"
        composition="$(echo "$dirname" | cut -d'_' -f1)"
        surface_index="$(echo "$dirname" | cut -d'_' -f2)"
        surface_number="$(echo "$dirname" | cut -d'_' -f3)"
        
        echo "  Parsed: composition=$composition, surface_index=$surface_index, surface_number=$surface_number"
        
        fermi="None"
        vacuum_energy="None"
        workfunc="None"
        
        # Check if calculation converged
        if grep -q "aborting loop because EDIFF is reached" "$dir/OUTCAR"; then
            echo "  Calculation converged"
            
            # Check if Python script exists
            if [[ ! -f "read_LOCPOT_digital.py" ]]; then
                echo "  ERROR: read_LOCPOT_digital.py not found!"
            else
                echo "  Running Python script..."
                
                # Extract upper-side vacuum potential with error handling
                if output=$(python read_LOCPOT_digital.py "$dirname" 2>&1); then
                    echo "  Python output: $output"
                    
                    flat_result=$(echo "$output" | grep "Test flat" | awk '{print $5}')
                    echo "  Flat result: $flat_result"
                    
                    if [[ "$flat_result" == "True" ]]; then
                        echo "  Flat test passed"
                        
                        # Extract vacuum energy
                        vacuum_energy=$(echo "$output" | grep "Vacuum energy:" | awk '{print $3}')
                        echo "  Vacuum energy: $vacuum_energy"
                        
                        # Extract the Fermi level - improved regex
                        fermi_line=$(grep -E "^\s*Fermi energy:" "$dir/OUTCAR" | tail -1)
                        if [[ -n "$fermi_line" ]]; then
                            fermi=$(echo "$fermi_line" | awk '{print $3}')
                            echo "  Fermi energy: $fermi"
                        else
                            echo "  WARNING: No Fermi energy line found"
                        fi
                    else
                        echo "  Flat test failed or not found"
                    fi
                else
                    echo "  ERROR: Python script failed with output: $output"
                fi
            fi
        else
            echo "  Calculation not converged (EDIFF not reached)"
        fi
        
        # Compute work function = vacuum – Fermi
        if [[ "$vacuum_energy" != "None" ]] && [[ -n "$vacuum_energy" ]] && [[ "$fermi" != "None" ]] && [[ -n "$fermi" ]]; then
            # Check if both values are numeric
            if [[ "$vacuum_energy" =~ ^-?[0-9]+\.?[0-9]*$ ]] && [[ "$fermi" =~ ^-?[0-9]+\.?[0-9]*$ ]]; then
                workfunc=$(echo "$vacuum_energy - ($fermi)" | bc -l)
                echo "  Work function calculated: $workfunc"
            else
                echo "  ERROR: Non-numeric values - vacuum_energy=$vacuum_energy, fermi=$fermi"
                workfunc="None"
            fi
        else
            echo "  Work function not calculated (missing values)"
        fi
        
        # Append a comma-separated line to CSV
        printf "%s,%s,%s,%s,%s,%s\n" \
            "$composition" \
            "$surface_index" \
            "$surface_number" \
            "$fermi" \
            "$vacuum_energy" \
            "$workfunc" \
            >> workfunction_results.csv
            
        echo "  Added to CSV"
    else
        echo "  OUTCAR not found, skipping"
    fi
    
    echo "  ---"
done

echo "Processing complete. Results saved to workfunction_results.csv"