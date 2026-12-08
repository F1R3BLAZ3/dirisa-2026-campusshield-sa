import os
import re
import pandas as pd

print("Files in current dir:", os.listdir('.'))

# Check which files exist
ops_file = 'SCAD_OPs_South_Africa_2.csv' if os.path.exists('SCAD_OPs_South_Africa_2.csv') else 'SCAD_OPs_South_Africa.csv'
events_file = 'scad_events_clean_2.csv' if os.path.exists('scad_events_clean_2.csv') else 'scad_events_clean.csv'
dd_file = 'SCAD_South_Africa_Data_Dictionary_2.csv' if os.path.exists('SCAD_South_Africa_Data_Dictionary_2.csv') else 'SCAD_South_Africa_Data_Dictionary.csv'

ops = pd.read_csv(ops_file, low_memory=False)
events = pd.read_csv(events_file, low_memory=False)
dd = pd.read_csv(dd_file, low_memory=False)

print("Using:", ops_file, events_file, dd_file)
print("OPs shape:", ops.shape)
print("Events shape:", events.shape)
print("Data Dictionary shape:", dd.shape)

print("\nData Dictionary columns:", list(dd.columns))
print("Data Dictionary sample:")
print(dd.head(15).to_string())

print("\nEvents sublocal value counts:")
print(events['sublocal'].value_counts(dropna=False))
print("Events unique eventid:", events['eventid'].nunique(), "out of", len(events))
print("OPs unique eventid:", ops['eventid'].nunique(), "out of", len(ops))
