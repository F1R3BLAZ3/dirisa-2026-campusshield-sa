import os
import re
import pandas as pd

print("Files in current dir:", os.listdir('.'))

ops = pd.read_csv('SCAD_OPs_South_Africa_2.csv', low_memory=False)
events = pd.read_csv('scad_events_clean_2.csv', low_memory=False)
dd = pd.read_csv('SCAD_South_Africa_Data_Dictionary_2.csv', low_memory=False)

print("OPs shape:", ops.shape)
print("OPs columns:", list(ops.columns))
print("Events shape:", events.shape)
print("Events columns:", list(events.columns))
print("Data Dictionary shape:", dd.shape)
print("Data Dictionary columns:", list(dd.columns))

print("\nOPs head(3):")
print(ops.head(3).T)
print("\nEvents head(3):")
print(events.head(3).T)
print("\nData Dictionary head(10):")
print(dd.head(10).to_string())
