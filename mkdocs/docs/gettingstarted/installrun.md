# Installing and running PCOT

There are two ways to install PCOT: with pip, which is simplest, or from the repository with
Anaconda and Poetry, which you need if you want to change PCOT or follow the latest development
version.

## Installing with pip

PCOT can be installed from [PyPI](https://pypi.org/project/pcot/) into any Python 3.11 or
3.12 environment (a fresh virtual environment or Conda environment is best):

```shell
pip install pcot
```

You can then run **pcot** to start the application, or `import pcot` to use it as a library - for
example from a [Jupyter notebook](../userguide/jupyter.md). To get updates, run
**pip install --upgrade pcot**.

A pip install doesn't include the camera data files, which describe each camera's filters, or
the reflectance target data used for calibration. Download them from
[pcot.aber.ac.uk](https://pcot.aber.ac.uk) and put them somewhere convenient. The first time
PCOT starts it will say it has no camera data and offer to let you choose a directory: choose
the one holding the camera files. It will offer the same for the reflectance target data.

## Installing from the repository

PCOT is a Python program (and library) with a number of dependencies,
notably numpy and PySide6 (the official Python interface to Qt).
We find the best way to manage these is to use
[Anaconda](https://anaconda.com/)
and
[Poetry](https://python-poetry.org/).
Installation has been tested on Windows 10,
MacOS and Ubuntu 20.04.

### Install Anaconda
The first thing you will need to do is install Anaconda, which can be done from here:

* Windows: https://docs.anaconda.com/anaconda/install/windows/
* Linux: https://docs.anaconda.com/anaconda/install/linux/
* MacOS: https://docs.anaconda.com/anaconda/install/mac-os/ (untested)

### Obtain the software

This can be done by
either downloading the archive from Github and extracting it into a new
directory,
or cloning the repository. In both cases, the top level directory should be
called
PCOT (this isn't really mandatory but makes the instructions below simpler).
The best way to download is this:

* Open an Anaconda shell window (see below)  
* If you have an SSH key set up for GitHub, type this command into the shell
(**changing the repository address if it is different**):
```shell
git clone git@github.com:AU-ExoMars/PCOT.git
```
* Otherwise type this:
```shell
git clone https://github.com/AU-ExoMars/PCOT.git
```
* You should now have a PCOT directory which will contain this file (as README.md)
and quite a few others.

#### Opening Anaconda's shell on different OSs
* **Windows:** Open the **Anaconda Powershell Prompt** application, which will have been installed when you
installed Anaconda. This can be found in the Start menu under Anaconda3,
or in the applications list in Anaconda Navigator (which is also in the Start
menu in the same place).
* **Linux and MacOS**: just open a Bash shell  

### Installing on Ubuntu / MacOS
Assuming you have successfully installed Anaconda and cloned or downloaded
PCOT as above:

* Open a bash shell
* **cd** to the PCOT directory (which contains this file).
* Run the command **conda create -n pcot python=3.11 poetry**.
This will create an environment called **pcot** which uses Python 3.11 and
the Poetry dependency and packaging manager. It may take some time.
* Activate the environment with **conda activate pcot**.
* Now run **poetry install**. This will set up all the packages PCOT is
dependent on and install PCOT. See [issues](issues.md#problems-with-pre-existing-python-packages) if you see errors here.
* You should now be able to run **pcot** to start the application.

### Installing on Windows
Assuming you have successfully installed Anaconda and cloned or downloaded PCOT as above:

* Open the Anaconda PowerShell Prompt application from the Start Menu.
* **cd** to the PCOT directory (which contains this file).
* Run the command **conda create -n pcot python=3.11 poetry**.
This will create an environment called **pcot** which uses Python 3.11 and the Poetry dependency
and packaging manager. It may take some time.
* Activate the environment with **conda activate pcot**.
* Now run **poetry install**. This will set up all the packages PCOT is dependent on and install
PCOT. See [issues](issues.md#problems-with-pre-existing-python-packages) if you see errors here.
* You should now be able to run **pcot** to start the application.

## Updating PCOT

If you installed PCOT with pip, run **pip install --upgrade pcot**.

If you installed from the repository, you can usually upgrade PCOT just by running **git pull** in
your PCOT directory, assuming you cloned it. If you downloaded it, you'll need to download
the PCOT directory again.

It's generally best to do **poetry install** once in a while to make sure
all the packages are correct, and you must do it if **poetry.lock** has changed.

### Upgrading to 1.1.0 MEXICO CROSS from an earlier version

PCOT 1.1.0 MEXICO CROSS uses newer versions of several packages, including PySide6 (6.9.3 to 6.12) and NumPy
(1 to 2), so **git pull** alone isn't enough: you need **poetry install** as well. Letting Poetry
upgrade PySide6 in place can leave it broken, because PySide6 is split into several packages which
share files. PCOT then fails to start with an error importing PySide6 - on Windows, typically
"DLL load failed while importing QtWidgets". To avoid this, remove the old PySide6 packages before
running **poetry install**:

```shell
git pull
conda activate pcot
pip uninstall -y PySide6 PySide6_Essentials PySide6_Addons PySide6_Pdf PySide6_WebEngine shiboken6
poetry install
```

pip will warn that some of these packages aren't installed; that's fine. The same commands will
repair an environment which has already been broken by upgrading without them.

### If all else fails: recreate the environment

If an update leaves PCOT not working and you can't fix it, you can always delete the Conda
environment and create it again. This is also necessary **if the Python version has changed**.
Your documents, settings and plugins are not stored in the environment, so they won't be affected.
In your PCOT directory:

```shell
conda deactivate
conda env remove -n pcot
conda create -n pcot python=3.11 poetry
conda activate pcot
poetry install
```

If you run PCOT inside PyCharm, you will need to point it at the new environment - see
[below](#running-pcot-inside-pycharm).

<!--- No longer necessary now that everything is in Pypi.
## One last step
Because the **pds4-tools** package isn't in any Anaconda reposities yet,
you'll need to install it manually. With the pcot environment active, run
```
pip3 install pds4-tools
```
-->

## Running PCOT
Once you have installed PCOT as above, you can run it by 
opening an Anaconda shell and entering the following commands:
```shell
conda activate pcot
pcot
```

## Running PCOT inside Pycharm
These instructions may be useful if you want to run PCOT inside a debugger - for example, if you 
are testing a custom node.

* First set up the Conda environment and interpreter:
    * Open PyCharm and open the PCOT directory as an existing project.
    * Open **File/Settings..** (Ctrl+Alt+S)
    * Select **Project:PCOT / Python Interpreter**
    * If the Python Interpreter is not already Python 3.11 with something like **anaconda3/envs/pcot/bin/python**
        * Select the cogwheel to the right of the Python Interpreter dropdown and then select  **Add**.
        * Select **Conda Environment**.
        * Select **Existing Environment**.
        * Select the environment: it should be something like **anaconda3/envs/pcot/bin/python**.
        * Select **OK**.
* Now set up the run configuration:
    * Select **Edit Configurations...** (or it might be **Add Configuration...**) from the configurations drop down in the menu bar
    * Add a new configuration (the + symbol) and select **Python**
    * Set **Script Path** to **PCOT/src/pcot/\_\_main\_\_.py**
    * Make sure the interpreter is something like **Project Default (Python 3.11 (pcot))**, i.e. the Python interpreter of the pcot environment.
* You should now be able to run and debug PCOT.

## Environment variables

It's a good idea, but not mandatory, to set the environment variable
**PCOT_USER** to a string of the form ```name <email>```. For example,
in Linux I have added the following to my **.bashrc** file:
```
export PCOT_USER="Jim Finnis <jcf12@aber.ac.uk>"
```
This data is added to all saved PCOT graphs. If the environment variable
is not set, the username returned by Python's getpass module is used
(e.g. 'jcf12').

## In case of problems
There are a few things which can stop PCOT running - see [issues](issues.md).
