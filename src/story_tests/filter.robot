*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser And Create Test References
Suite Teardown    Close Browser
Test Setup        Go To    ${HOME_URL}

*** Test Cases ***
Smart Search Extends When Advanced Is Clicked
    Click    text=Advanced
    Get Url    ^=    ${HOME_URL}/
    Page Should Contain Text    Searched field
    Page Should Contain Text    Min year
    Page Should Contain Text    Max year
    Page Should Contain Text    Reference type

Filter By Reference Type Finds Only Matching Articles
    Click    text=Advanced
    Select Value    reference_type    article
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Contain Text    meikalainen123
    Page Should Not Contain Text    dawkins2009
    Page Should Not Contain Text    harjulehto2023

Search By Author And Reference Type Finds Matching Article
    Click    text=Advanced
    Fill Field    search    Tylsät
    Select Value    reference_type    article
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Contain Text    meikalainen123
    Page Should Not Contain Text    dawkins2009
    Page Should Not Contain Text    harjulehto2023

Search By Non-Matching Query Returns No Results
    Click    text=Advanced
    Fill Field    search    reaali
    Select Value    reference_type    article
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Not Contain Text    meikalainen123
    Page Should Not Contain Text    dawkins2009
    Page Should Not Contain Text    harjulehto2023

Search Specific Field By Substring Finds All Matching Publishers
    Click    text=Advanced
    Fill Field    search    e
    Select Value    searched_field    publisher
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Contain Text    dawkins2009
    Page Should Contain Text    harjulehto2023
    Page Should Not Contain Text    meikalainen123

Filter By Publish Year Range Excludes Older References
    Click    text=Advanced
    Fill Field    year_min    2010
    Fill Field    year_max    2026
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Not Contain Text    dawkins2009
    Page Should Contain Text    meikalainen123
    Page Should Contain Text    harjulehto2023

Filter By Publish Year Range Excludes Newer References
    Click    text=Advanced
    Fill Field    year_min    2009
    Fill Field    year_max    2009
    Click    text=Filter
    Get Url    ^=    ${HOME_URL}/search?
    Page Should Contain Text    dawkins2009
    Page Should Not Contain Text    meikalainen123
    Page Should Not Contain Text    harjulehto2023

*** Keywords ***
Open And Configure Browser And Create Test References
    Open And Configure Browser
    Reset Database
    Create Book Reference    dawkins2009    book    Richard Dawkins    The Greatest Show on Earth: The Evidence for Evolution    2009    Free Press
    Create Book Reference    harjulehto2023    book    Petteri Harjulehto    Analyysiä reaaliluvuilla    2023    Gaudeamus
    Create Article Reference    meikalainen123    article    Matti Meikäläinen    Kokeilupainos    2026    Tylsätkirjat    Volyymi    210-212