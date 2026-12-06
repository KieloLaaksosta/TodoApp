*** Settings ***
Resource    resource.robot
Suite Setup    Open And Configure Browser And Reset Database And Create Test Reference
Suite teardown    Close Browser

*** Test Cases ***
User Can Parse Metadata With DOI
    Go To    ${HOME_URL}
    Click    text=Add new reference

    Fill Field    doi    10.1207/s15430421tip4102_2
    Click    id=doi_search

    Wait For Elements State    id=title    visible

    ${title}=    Get Property    id=title    value
    Should Be Equal    ${title}    Becoming a Self-Regulated Learner: An Overview

    ${author}=    Get Property    id=author    value
    Should Be Equal    ${author}    Zimmerman, Barry J.

    ${year}=    Get Property    id=year    value
    Should Be Equal    ${year}    2002

    ${journal}=    Get Property    id=journal    value
    Should Be Equal    ${journal}    Theory Into Practice

    ${volume}=    Get Property    id=volume    value
    Should Be Equal    ${volume}    41

    ${pages}=    Get Property    id=pages    value
    Should Be Equal    ${pages}    64-70

User Can Parse Metadata With ACM
    Go To    ${HOME_URL}
    Click    text=Add new reference

    Fill field    acm_url    https://dl.acm.org/doi/10.1145/2380552.2380613
    Click    id=acm_search

    Wait For Elements State    id=title    visible

    ${title}=    Get Property    id=title    value
    Should Be Equal    ${title}    Three years of design-based research to reform a software engineering curriculum

    ${author}=    Get Property    id=author    value
    Should Be Equal    ${author}    Luukkainen, Matti and Vihavainen, Arto and Vikberg, Thomas

    ${year}=    Get Property    id=year    value
    Should Be Equal    ${year}    2012

    ${journal}=    Get Property    id=journal    value
    Should Be Equal    ${journal}    Proceedings of the 13th annual conference on Information technology education

    ${volume}=    Get Property    id=volume    value
    Should Be Empty    ${volume}

    ${pages}=    Get Property    id=pages    value
    Should Be Equal    ${pages}    209-214

*** Keywords ***
Go To Reference
    [Arguments]    ${title}
    Go To    ${HOME_URL}
    Click    text=${title}
