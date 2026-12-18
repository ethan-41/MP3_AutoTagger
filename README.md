# MP3_AutoTagger
MP3_AutoTagger – Audio metadata editor<br>
v1.0.0 ==> 18/12/26<br>

A tool to update audio metadata and reorganize files and directories automatically.<br>
Available in: **English**, **French**, **Spanish**, **Korean**, **Modern Greek**<br>

## User:
If you only wish to use the MP3_AutoTagger system, please download only 'MP3_AutoTagger.exe':<br>

MP3_AutoTagger/<br>
└── dist/<br>
    └── MP3_AutoTagger.exe<br>

If you wish to add changes to the interface, download the python file 'MP3_AutoTagger.py' (along with its icon 'MP3_AutoTagger.ico'):<br>

MP3_AutoTagger/<br>
├── MP3_AutoTagger.py<br>
└── MP3_AutoTagger.ico<br>

Then, in a Windows Powershell:<br>
1- Navigate to the target directory<br>
2- Recompile the executable with the following code lines:<br><br>
`Set-ExecutionPolicy -Scope Process Bypass`<br><br>
`.\.venv\Scripts\Activate.ps1`<br><br>
`pyinstaller --onefile --windowed --clean --icon="MP3_AutoTagger.ico" --add-data="MP3_AutoTagger.ico;." --collect-all odf --collect-all mutagen --collect-all pandas --exclude-module pandas.tests --hidden-import pandas._libs.tslibs.base --hidden-import tkinter MP3_AutoTagger.py`<br><br>
→ This generates a new executable ('MP3_AutoTagger.exe') from the updated code<br>

## Input - Audio file types:
- .mp3
- .flac
- .m4a
- .aac
- .ogg
- .opus
- .wav

## Input - Metadata information:
- Through an .ods file
- Directly within the interface

## The .ods file must include following information (give one of this names to the columns):
- SONG TITLE = ["titre", "title", "morceau", "track", "song", "name"]
- ARTIST NAME = ["artiste", "artist", "artists", "interprète", "interprete"]
- ALBUM ARTIST NAME = ["album_artist", "album artist", "artiste de l'album", "albumartist"]
<br>→ Album Artist Name can be left blank. In this case, Artist Name will be used for Album Artist Name. 
- ALBUM TITLE ["album", "single"]
- YEAR ["année", "annee", "year", "date"]
- GENRE ["genre", "style"]
- TRACK = ["numéro", "numero", "track", "piste", "n°", "no", "#", "song_number"]
- DISC NUMBER = ["disque", "disc", "cd", "volume", "disc_number"]
- COVER = ["pochette", "image", "cover", "artwork", "vignette", "fichier"]
<br>→ Cover: [The name of the file + extension name] must be written.

## Interface:
- Can be open with "MP3_AutoTagger.exe"
- Allows to choose a AUDIO file (music file), a IMAGE file (cover of the album)
- Allows to add a new line of metadata
- Click "Process" to change automatically the metadata of the audio files

## Process:
The processing stages involve:<br>
1- Matching of one title in the metadata with the name of an audio file<br>
2- Changing the metadata of the audio file to the metadata information given by the user (through an .ods file or within the interface)<br>
3- Placing the audio files in an organized environnement with directories such as:<br>

Music/<br>
├── Artist_1/<br>
│<s><s><s>├── Album_1/<br>
│<s><s><s>│<s><s><s>├── Song_1.mp3<br>
│<s><s><s>│<s><s><s>└── Song_2.mp3<br>
│<s><s><s>└── Album_2/<br>
│<s><s><s><s><s><s>└── Song_1.mp3<br>
└── Artist_2/<br>
<s><s><s>└── Album_1/<br>
<s><s><s><s><s><s>└── Song_1.mp3<br>