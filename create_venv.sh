
#WARNING  Need to source the script, not run it 
rm venv -rf
mkdir venv

python3.10 -m venv venv

source venv/bin/activate

# Package install
python -m pip install pyuvm
