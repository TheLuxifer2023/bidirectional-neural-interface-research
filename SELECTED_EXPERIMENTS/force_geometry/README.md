# EEG, EMG, and independent force geometry

Verify the exported sample geometry of one preselected published ramp. The script authenticates S1.zip by length and SHA-256, opens the one allowlisted member, checks its CRC and SHA-256, and reads HDF5 metadata for EEG and EMG. It reads AUX values only to count finite samples and changes between consecutive finite samples. The temporary selected file is removed on completion.

Expected values are 53,763 samples at 2,048 Hz across 64 EEG channels, 64 active EMG channels, and one AUX force trace. AUX has 53,763 finite samples and 51,248 adjacent changes. This supports shared digital indexing in this record. It provides no estimate of analog skew, absolute force scaling, or pre-movement intention.

Obtain the original authorized 1,460,995,149-byte S1.zip from the provider. Allow less than 20 MB of additional temporary member storage, with RAM for h5py and a 53,763-element AUX vector.

```text
python SELECTED_EXPERIMENTS/force_geometry/run.py --archive path/to/S1.zip
```

[HybridNeuro deposit and CC BY 4.0 terms](https://hdl.handle.net/20.500.12556/DKUM-96398) · [Official S1 attachment](https://dk.um.si/Dokument.php?dn=&id=201732)
