*** Settings ***
Resource  resource.robot
Suite Setup      Open And Configure Browser
Suite Teardown   Close Browser
Test Setup       Reset Database

*** Test Cases ***
Page Loads And Displays Reference Helper
    Go To   ${HOME_URL}
    Page Should Contain Text   Reference helper

User Can Add A New Reference
    Create Book Reference    meikalainen123    book    Matti Meikäläinen    Kokeilupainos    2026    Tylsätkirjat
    
    Get Url    ==    ${HOME_URL}/
    Page Should Contain Text    meikalainen123
    Page Should Contain Text    Matti Meikäläinen
    Page Should Contain Text    Kokeilupainos
    Page Should Contain Text    2026

User Can Add A New Article Reference
    Create Article Reference    1234meikalainen    article    Martti Meikä    Kokeilu    2020    Some Journal    3    26--31
    
    Get Url    ==    ${HOME_URL}/
    Page Should Contain Text    1234meikalainen
    Page Should Contain Text    Kokeilu
    Page Should Contain Text    Martti Meikä
    Page Should Contain Text    2020

User Can Delete A Reference
    Go To    ${HOME_URL}
    Click    text=Add new reference
    
    Fill Field    bibtex_key      meikalainen123
    Select Value  reference_type  book
    Fill Field    author          Matti Meikäläinen
    Fill Field    title           Kokeilupainos
    Fill Field    year            2026
    Fill Field    publisher       Tylsätkirjat
    
    Click    text=Add Reference

    Check Checkbox    id=meikalainen123
    Handle Future Dialogs    action=accept
    Click    text=Delete selected

    Get Url     ==    ${HOME_URL}/
    Page Should Contain Text    Deleted references meikalainen123
    Page Should Not Contain Text    Kokeilupainos

User Can Delete An Article Reference
    Create Article Reference    1234meikalainen    article    Martti Meikä    Kokeilu    2020    Some Journal    3    26--31

    Check Checkbox    id=1234meikalainen
    Handle Future Dialogs    action=accept
    Click    text=Delete selected

    Get Url     ==    ${HOME_URL}/
    Page Should Contain Text    Deleted references 1234meikalainen
    Page Should Not Contain Text    Kokeilu

User Can Navigate To BibTex Page
    Go To    ${HOME_URL}
    Create Article Reference    1234meikalainen    article    Martti Meikä    Kokeilu    2020    Some Journal    3    26--31
    Check Checkbox    id=1234meikalainen
    Click    text=Generate BibTeX
    Page Should Contain Text    Download

User Can Edit Reference
    Go To    ${HOME_URL}
    Click    text=Add new reference
    
    Fill Field    bibtex_key      meikalainen123
    Fill Field    author          Matti Meikäläinen
    Fill Field    title           Kokeilupainos
    Fill Field    year            2026
    Fill Field    publisher       Tylsätkirjat
    
    Click    text=Add Reference

    Click    text=Edit

    Clear Field    bibtex_key
    Clear Field    author
    Clear Field    title
    Clear Field    year
    Clear Field    publisher

    Fill Field    bibtex_key      Martin09
    Fill Field    author          Martin, Robert
    Fill Field    title           Clean Code
    Fill Field    year            2008
    Fill Field    publisher       Prentice Hall
    
    Click    button >> text=Update reference

    Get Url    ==    ${HOME_URL}/reference/Martin09

User Can Edit Article Reference
    Create Article Reference    1234meikalainen    article    Martti Meikä    Kokeilu    2020    Some Journal    3    26--31

    Click    text=Edit

    Clear Field    bibtex_key
    Clear Field    journal

    Fill Field    bibtex_key    Key333
    Fill Field    journal       Some Other Journal

    Click    button >> text=Update reference

    Get Url    ==    ${HOME_URL}/reference/Key333
    Page Should Contain Text    Some Other Journal