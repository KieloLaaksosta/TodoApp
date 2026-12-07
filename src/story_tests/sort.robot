*** Settings ***
Resource          resource.robot
Suite Setup       Open And Configure Browser And Create Test References
Suite Teardown    Close Browser
Test Setup        Go To    ${HOME_URL}

*** Test Cases ***
By default sorted by addition order
    ${keys}=    Get Reference Keys In Order
    Should Be Equal    ${keys}    ${{ ['dawkins2009', 'harjulehto2023', 'meikalainen123'] }}

Order by author ascending works
    Click    css=button[aria-label="Sort Author ascending"]
    ${keys}=    Get Reference Keys In Order
    # Matti Meikäläinen -> Petteri Harjulehto -> Richard Dawkins
    Should Be Equal    ${keys}    ${{ ['meikalainen123', 'harjulehto2023', 'dawkins2009'] }}

Order by author descending works
    Click    css=button[aria-label="Sort Author descending"]
    ${keys}=    Get Reference Keys In Order
    # Richard Dawkins -> Petteri Harjulehto -> Matti Meikäläinen
    Should Be Equal    ${keys}    ${{ ['dawkins2009', 'harjulehto2023', 'meikalainen123'] }}

Order by year ascending works
    Click    css=button[aria-label="Sort Year ascending"]
    ${years}=    Get Reference Years In Order
    Should Be Equal    ${years}    ${{ ['2009', '2023', '2026'] }}

Order by year descending works
    Click    css=button[aria-label="Sort Year descending"]
    ${years}=    Get Reference Years In Order
    Should Be Equal    ${years}    ${{ ['2026', '2023', '2009'] }}

Order by key ascending and descending works
    Click    css=button[aria-label="Sort Key ascending"]
    ${asc_keys}=    Get Reference Keys In Order
    Should Be Equal    ${asc_keys}    ${{ ['dawkins2009', 'harjulehto2023', 'meikalainen123'] }}

    Click    css=button[aria-label="Sort Key descending"]
    ${desc_keys}=    Get Reference Keys In Order
    Should Be Equal    ${desc_keys}    ${{ ['meikalainen123', 'harjulehto2023', 'dawkins2009'] }}

*** Keywords ***
Open And Configure Browser And Create Test References
    Open And Configure Browser
    Reset Database
    Create Book Reference    dawkins2009    book    Richard Dawkins    The Greatest Show on Earth: The Evidence for Evolution    2009    Free Press
    Create Book Reference    harjulehto2023    book    Petteri Harjulehto    Analyysiä reaaliluvuilla    2023    Gaudeamus
    Create Book Reference    meikalainen123    book    Matti Meikäläinen    Kokeilupainos    2026    Tylsätkirjat

Get Reference Keys In Order
    ${keys}=    Evaluate JavaScript    css=#references    el => Array.from(el.querySelectorAll("tr th[scope='row']")).map(th => th.textContent.trim())
    RETURN    ${keys}

Get Reference Years In Order
    ${years}=    Evaluate JavaScript    css=#references    el => Array.from(el.querySelectorAll("tr")).map(tr => tr.children[5]?.textContent.trim())
    RETURN    ${years}